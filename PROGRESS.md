# Estado del motor independiente

## 1.2.0 · Salida VGA

El juego, el editor y los paquetes usan VGA. Se han retirado el selector de vídeo, el acceso con F10 y las tablas y pruebas EGA. La elección anterior se mantenía solo durante la sesión. Las partidas siguen teniendo el mismo formato. Se compararon 111 vistas antes y después del cambio, con 5.437.440 píxeles idénticos. Las versiones anteriores se describen con los modos que admitían en su momento.

## 1.0.0 · Validación de la versión

La base jugable es 0.62.204. En Windows se compiló desde el ZIP de 2.333 archivos de fuentes y recursos, sin los archivos DOS. El ejecutable coincidió byte a byte con la compilación del repositorio y completó ambos finales. En Chromium se comprobaron la entrega del folleto, el cruce del laberinto, el guardado, la carga, el collar y la huida del barco fantasma. La prueba espera a que la cámara termine de desplazarse al este.

Los [resultados por plataforma](https://github.com/fidow/isla-engine/actions/workflows/release.yml) determinan si se publican los paquetes.

## 0.62.204 · Azar, negociación y partidas restauradas

Las escenas que guardan una sola semilla usan el mismo generador que los guiones. Los transeúntes y las cuevas conservan la compatibilidad con las partidas antiguas. Stan recuerda las visitas y el rechazo de ofertas en efectivo. Se probaron la financiación, los extras y las contraofertas.

En el barco fantasma, usar la jarra con la manteca ya no recoge manteca. Repetir las herramientas sobre el cajón abierto ya no reinicia la apertura. Pasaron las 23 pruebas nativas en Windows. Se completaron 12 partidas con los seis órdenes de reclutamiento y ambos finales. Tras cada una de las 36 cargas se continuó jugando desde la copia restaurada.

## 0.62.203 · Guardado, diálogos e inventario

Se recuperaron 12 guardados que fallaban al regresar a Mêlée. El cargador interpretaba los datos de la tienda como si empezara el desenlace. La prueba de recorrido comprobó 8.902 guardados antes de órdenes en los seis órdenes de reclutamiento con ambos finales. Cada copia conserva la ubicación, la posición y los datos al volver a guardarla. La partida principal continúa sin sustituirla por la copia.

Otis explica la acusación, las flores y la conspiración. Las partidas conservan los temas tratados. Se mantiene la opción de preguntar por la comida antes de presentarse. En la cocina, usar el caldero con el pétalo lo consume sin añadir un ingrediente. El orden inverso conserva el pétalo. Pasaron las pruebas locales de Otis, cocina y pueblo.

## 0.62.202 · Entrega de los cinco plátanos

El mono empieza a seguir a Guybrush en el paso 102 y el jugador recupera el control en el 105. La negativa al ofrecer la brújula tarda nueve pasos. La [sonda de la entrega](research/mono.md#entrega-de-fruta) contrasta 184 muestras con DOS. La prueba nativa comprueba qué plátano desaparece en cada entrega.

Windows superó las 20 pruebas. En Chromium se comprobaron las cinco entregas y los tres mensajes de hambre. Ambos finales coinciden en Windows y web con VGA y EGA. Cada recorrido añade 350 pasos respecto a 0.62.201, con las mismas 87 ubicaciones y 178 conexiones.

## 0.62.201 · Guardado del mono en el claro

El mono tarda 96 pasos en [trepar y bajar del árbol](research/mono.md#subida-al-árbol). El guardado conserva la ruta, la pausa y la animación. La prueba de DOS compara los 32 ciclos de la trepa y el regreso al traje de paseo.

La escena coincide píxel a píxel al continuar desde el paso 49 con y sin recarga. Windows superó las 20 pruebas. Ambos finales coinciden en Windows y web con VGA y EGA. Se mantienen las 87 ubicaciones y las 178 conexiones, con la misma secuencia y duración total que en 0.62.200.

## 0.62.200 · El mono y los saludos de la isla

El mono y los 22 objetos que admiten el saludo de SC 165 comparten los sorteos con el poblado y el laberinto. El contador sigue avanzando tras el octavo saludo. La [sonda](research/mono.md#sorteos-de-la-isla) comprueba 31 esperas en DOS y contrasta 198 secuencias con el motor. Las pruebas de guardado reanudan la marcha y la espera del mono en el mapa. El nuevo orden de sorteos reveló una rampa sin cueva visible. La prueba de recorrido busca el rótulo del otro paso y, al cambiar de altura, examina primero la cueva cercana.

Windows superó las 20 pruebas. Los dos finales coinciden en Windows y web con VGA y EGA. Se mantienen las 87 ubicaciones y las 178 conexiones. Respecto a 0.62.199, el regreso con Herman requiere 211 pasos menos y el de la tripulación 1.976 menos.

## 0.62.199 · Gestos de los habitantes del poblado

Los habitantes mantienen el gesto al cargar la partida y los sorteos continúan al salir del poblado. La prueba de [LS 215](research/aldea.md#gestos-después-de-la-promesa) compara 1.200 ciclos con DOS. La prueba nativa carga también una partida sin el nuevo campo y rechaza índices y tiempos fuera de rango.

Windows superó las 20 pruebas. Los dos finales coinciden en Windows y web con VGA y EGA. Se mantienen las 87 ubicaciones y las 178 conexiones, con la misma secuencia de salas y duración total que en 0.62.198.

## 0.62.198 · La bienvenida del poblado

El portavoz comienza a hablar mientras Guybrush termina de acercarse. Los tres anfitriones siguen las zonas transitables. La [prueba de viajes](research/aldea.md#la-bienvenida) compara 190 muestras con las rutas de DOS y usa el planificador original para verificar el comienzo de la primera frase en el paso 66. Guybrush llega en el paso 102.

Windows superó las 20 pruebas. Los dos finales coinciden en Windows y web con VGA y EGA. Se mantienen las 87 ubicaciones y las 178 conexiones. Los cambios de entrada y bienvenida desde 0.62.196 añaden 134 pasos a cada recorrido.

## 0.62.197 · Entrada al poblado

Al llegar desde el norte, Guybrush sigue la pendiente y se puede interrumpir su marcha. Si salen a recibirlo, cambia el destino tras el primer ciclo. La [prueba de viajes](research/README.md#viajes-con-guybrush) coteja con DOS 84 ciclos de cuatro rutas, incluidas las dos de la explanada. Queda medir el momento de la primera frase de los anfitriones.

Windows superó las 20 pruebas. El servidor local entregó el HTML, el JavaScript y el WebAssembly del paquete web sin diferencias de contenido.

## 0.62.196 · Entradas a la explanada

Guybrush recorre la distancia desde la entrada en lugar de aparecer al final. Se comprobaron [23 ciclos de marcha](docs/motor.md#la-explanada) y la interrupción mediante una nueva orden. El mono espera ocho ciclos del guion al llegar y conserva la espera pendiente al cargar. El [contraste de viajes](research/README.md#viajes-con-guybrush) cubre los argumentos de las 156 llamadas fijas y 26 combinaciones de la llamada indirecta de SC 118.

Windows superó las 20 pruebas. Los dos finales coinciden en Windows y web con VGA y EGA. Se mantienen las 87 ubicaciones y las 178 conexiones recorridas. Las dos entradas desde el este y una desde el santuario añaden 90 pasos en cada recorrido respecto a 0.62.195.

## 0.62.195 · Primer plano al abrir la jaula

El [primer plano de Guybrush](research/meathook.md#primer-plano-y-vuelta-a-la-escena) usa los tiempos del planificador de DOS. Se compararon las seis imágenes y las 48 peticiones de sonido durante 144 pasos. Si se invierte el orden de los guiones en la prueba de DOS, el plano termina tres pasos antes. Escape sólo salta la primera apertura.

Windows superó las 20 pruebas y Chromium verificó la visita a Meathook. Los dos finales conservan los tiempos y ubicaciones de 0.62.194 en Windows y web con VGA y EGA. El informe opcional de research/lotes.py agrupa las 1.141 asociaciones parciales en 474 conjuntos por archivo y comportamiento.

## 0.62.194 · Escape al reclutar a Meathook

Escape ya no termina el reclutamiento al tocar al loro ni durante «No me lo creo». Funciona desde que Meathook se dirige a la manija. La despedida normal espera dos ciclos completos. En [la rutina original](research/escape_meathook.py) se comprobaron el salto y las tres marcas de progreso que comparten las dos salidas.

Windows superó las 20 pruebas y Chromium verificó el uso de Escape antes y después de la primera réplica. Los dos finales coinciden en Windows y web con VGA y EGA. Respecto a 0.62.193 la vuelta a la costa se retrasa cuatro pasos en ambas rutas y se alcanza el mapa en el mismo instante.

## 0.62.193 · El cierre de la jaula de Meathook

El loro sigue animado hasta que Meathook alcanza la manija. El descenso de la puerta y el movimiento del personaje se conservan al avanzar las frases con el ratón. Se verificaron [22 ciclos de marcha y 25 alturas de la puerta](docs/motor.md#reclutar-a-meathook).

Windows superó las 20 pruebas. Los dos finales coinciden en Windows y web con VGA y EGA. Respecto a 0.62.192 se vuelve a la costa 144 pasos después en ambos recorridos y se alcanza el mapa en el mismo instante. Chromium también superó la prueba de huida, reclutamiento y regreso.

## 0.62.192 · Animaciones y respuestas en casa de Meathook

El fondo evita repetir la imagen anterior y el loro alterna sus dos imágenes con pausas variables. Los [seis menús de Meathook](docs/motor.md#reclutar-a-meathook) comparten el generador con ambas animaciones. Se conserva la fase de cada una al guardar y cargar.

Coinciden las imágenes elegidas y los dos registros en 840 ciclos de DOS. Windows superó las 20 pruebas. Ambos finales mantienen las salas y tiempos de 0.62.191 en Windows y web con VGA y EGA. En Chromium se comprobaron también la recarga ante la jaula, la huida, el reclutamiento y el regreso.

## 0.62.191 · La adivina y las respuestas de Guybrush

La adivina cambia de postura cada 153 pasos y recupera su fase al cargar. La animación y los cuatro menús usan el mismo generador que el vigía. Se contrastaron [104 ciclos por menú](docs/motor.md#visiones-de-la-tienda-vudú) con los dos guiones de DOS en paralelo.

Windows superó las 20 pruebas. Ambos finales mantienen las salas y tiempos de 0.62.190 en Windows y web con VGA y EGA. En Chromium se comprobó también la consulta, el cruce del cable, el reclutamiento de Meathook y la visita posterior.

## 0.62.190 · Cambiar de rumbo mientras la guía busca una salida

Guybrush termina el tramo en curso si recibe una orden sin ruta. La guía usa su nueva posición en el siguiente intento. Se compararon [212 desvíos](research/laberinto.md#desviar-la-marcha-durante-la-búsqueda) con DOS, tanto en marcha continua como al recargar en reposo.

Windows superó las 20 pruebas. Ambos finales mantienen las salas y tiempos de 0.62.189 en Windows y web con VGA y EGA. También pasaron las 1.163 interrupciones de la búsqueda y las 935 recargas.

## 0.62.189 · Salir mientras busca la guía

Al abandonar la sala se conservan los sorteos y los giros realizados hasta la salida. Se compararon [1.163 interrupciones de la búsqueda](research/laberinto.md#salir-durante-la-búsqueda), incluidas 935 repetidas después de guardar y cargar.

Windows superó las 20 pruebas. Ambos finales mantienen las salas y tiempos de 0.62.188 en Windows y web con VGA y EGA. Se verificaron también las 256 entradas con y sin la cabeza, las 128 entradas consecutivas con y sin recarga y las 60 combinaciones de puerta y verbo.

## 0.62.188 · Verbos de las cuevas y orientación de la guía

Solo «Ir a» activa las cuatro puertas móviles. La fija conserva su comportamiento especial. Se contrastaron [60 combinaciones de puerta y verbo](research/laberinto.md#verbos-de-las-puertas) y [128 entradas consecutivas](research/laberinto.md#orientación-entre-entradas) con y sin recarga. Conservar la orientación del actor auxiliar afecta a 66 de las esperas medidas.

Windows superó las 20 pruebas. Los dos finales conservan las salas y los tiempos de 0.62.187. Windows y web coinciden en VGA y EGA. Se verificaron también las 58 entradas con el primer movimiento y las 256 entradas de la prueba de posesión de la cabeza.

## 0.62.187 · Entrar con y sin la cabeza del navegante

La búsqueda de una pista se inicia al entrar si Guybrush tiene la cabeza, aunque no la lleve en la mano. Cada intento usa la posición de Guybrush en ese momento del paseo. La [comparación de entradas](research/laberinto.md#la-primera-pista-al-entrar) cubre 256 entradas, las 24 combinaciones de piezas con puertas móviles y 290 intentos. La prueba ampliada de 1.024 recorridos con guardado y carga llegó al acantilado.

Windows superó las 20 pruebas. Los dos finales conservan las salas de 0.62.186. La llegada al acantilado con Herman se adelanta 35 pasos de simulación y la de la tripulación mantiene su tiempo. Windows y web coinciden en VGA y EGA. Las 58 entradas incluyen 20 cruces y 38 puertas como primer movimiento. Se verificaron también los 422 intentos de los cruces y las 912 órdenes de marcha del actor auxiliar.

## 0.62.186 · Tiempo de espera de la guía

La cabeza del navegante puede leer el resultado en el mismo ciclo al quedar libre un turno tras el cambio de pieza. La [prueba de tiempos](research/laberinto.md#cuándo-se-recoge-cada-intento) coteja 422 intentos en 112 cruces. Hay 420 lecturas y dos cancelaciones. El motor acumulaba de uno a nueve ciclos adicionales en 33 cruces.

Windows superó las 20 pruebas. Los dos finales mantienen las salas de 0.62.185 y llegan al acantilado 55 pasos de simulación antes. Los tiempos coinciden en Windows y web con VGA y EGA. Se verificaron también 80 secuencias de giro y entrega, y 60 cruces con distintas distribuciones de turnos.

## 0.62.185 · La guía durante el cruce

La guía conserva los intentos ya realizados si cambia una pieza mientras sigue buscando una salida. Cuando la puerta indicada queda fuera de alcance, F8 señala primero el paso disponible. La [comparación de 112 cruces](research/laberinto.md#la-guía-durante-el-cambio-de-pieza) comprueba las piezas elegidas, la pista y los registros aleatorios al terminar la búsqueda. La prueba ampliada de 1.024 recorridos del laberinto con guardado y carga llegó al acantilado en todos los casos.

Windows superó las 20 pruebas. Ambos finales mantienen las salas de 0.62.184. La llegada al acantilado se retrasa 106 pasos de simulación con Herman y 1.663 con la tripulación. Los tiempos de Windows y web coinciden en VGA y EGA. Se volvieron a verificar las 56 sustituciones y los 2.429 ciclos de regreso.

## 0.62.184 · El suelo tras sustituir una pieza

La zona 29 del laberinto se abre o se cierra según el orden de sustitución de las piezas. Las partidas guardan la diferencia cuando hace falta. La [comparación con DOS](research/laberinto.md#sustitución-y-zona-29) detectó tres discrepancias al observar las zonas directamente. Tras corregirlas coinciden las 56 sustituciones, los registros del generador y los 2.429 ciclos de vuelta.

Windows superó las 20 pruebas. Los dos finales conservan salas y tiempos de 0.62.183 en Windows y web con VGA y EGA. También coinciden las 118 vueltas controladas en 4.969 ciclos.

## 0.62.183 · Volver por el laberinto

La cámara espera a que Guybrush rebase el punto donde se detuvo al cruzar. Las partidas conservan ese límite cuando el suelo impide llegar a la posición prevista. La [prueba de vuelta](research/laberinto.md#cruce-de-vuelta) compara 118 órdenes en 4.969 ciclos con DOS, con la pieza de recambio fijada para cada caso.

Windows superó las 20 pruebas. Ambos finales mantienen las mismas salas que en 0.62.182 y llegan al acantilado tres pasos de simulación después. Windows y web coinciden en VGA y EGA. Se comprobaron las 58 entradas del laberinto.

## 0.62.182 · La cámara al cruzar el borde

El laberinto comprueba el borde antes de mover a Guybrush, con el orden del bucle de DOS. La primera franja se desplaza al ejecutar la segunda orden de marcha. La [comparación del cruce](research/laberinto.md#segunda-orden-de-marcha) coteja 116 intentos en 5.427 ciclos, incluidos 56 cruces completos.

Windows superó las 20 pruebas. Los dos recorridos mantienen las salas de 0.62.181. La llegada al acantilado se retrasa 11 pasos con Herman y ocho con la tripulación. Los tiempos de Windows y web coinciden en VGA y EGA. Se comprobaron las 58 entradas al laberinto.

## 0.62.181 · Pasos de Guybrush en el laberinto

Guybrush recorre el suelo del laberinto con la escala de cada zona y conserva el avance fraccionario entre pasos. Desde la puerta 538 tarda cinco ciclos en llegar a (585,53). Si no hay camino, espera dos ciclos sin desplazarse. La [prueba de marcha](research/laberinto.md#marcha-de-guybrush-en-las-catacumbas) compara 140 órdenes aisladas con DOS. Queda medir las órdenes que cambian al rebasar el borde de la pantalla.

Windows superó las 20 pruebas. Coinciden con DOS las posiciones, orientaciones y zonas en 3.790 ciclos. Las salas visitadas son las mismas que en 0.62.180. La llegada al acantilado se retrasa 1.064 pasos con Herman y 833 con la tripulación. Los tiempos de Windows y web coinciden en VGA y EGA. Se comprobaron las 58 entradas al laberinto.

## 0.62.180 · La cabeza del navegante durante la marcha

El traje de marcha ya incluye la cabeza. Mientras Guybrush camina, el motor oculta la capa independiente y conserva su avance para que reaparezca al parar. Un cambio de orientación reinicia la animación. Se contrastan [140 secuencias](research/laberinto.md#marcha-e-interrupciones-del-giro) y se comprueba por separado la llegada en 32 marchas de DOS.

Windows superó las 20 pruebas. Los dos finales conservan las salas y tiempos de 0.62.179. Las rutas coinciden en Windows y web con VGA y EGA. Se comprobaron las 58 entradas al laberinto, los 1.856 dibujos y los 5.232 pasos de marcha, giro y reposo.

## 0.62.179 · Velocidad del giro del navegante

La búsqueda y el giro de la cabeza avanzan cada tres pasos a 30 Hz. Antes duraban cinco pasos por imagen. La [prueba de cadencia](research/laberinto.md#cadencia-del-giro) contrasta seis acciones y cuatro orientaciones en 384 ciclos de DOS. El cuerpo mantiene su propio reloj. La fase exacta al interrumpir la marcha queda pendiente.

Windows superó las 20 pruebas. Ambos recorridos mantienen las salas de 0.62.178. El jugador automático llega al acantilado 115 pasos antes con Herman y 90 antes con la tripulación. Los tiempos coinciden entre Windows y web con VGA y EGA. Se comprobaron los 1.856 dibujos y las 58 entradas al laberinto.

## 0.62.178 · Visibilidad del navegante en las entradas

La [comparación del traje 92](research/laberinto.md#perfiles-ocultos-por-la-roca) coteja 1.856 dibujos con la rutina VGA de DOS. La roca oculta siete píxeles de la cabeza en la entrada 508 de las piezas 1 y 11. El recorrido reconoce las dos referencias parcialmente ocultas y vuelve a comprobar el perfil al llegar, sin esperar 120 pasos adicionales.

Windows superó las 20 pruebas. Los dos recorridos mantienen las salas de 0.62.177. El jugador automático llega al acantilado 244 pasos antes con Herman y cinco antes con la tripulación. Coinciden los tiempos entre Windows y web con VGA y EGA. Se verificaron las 58 entradas al laberinto.

## 0.62.177 · El navegante busca la salida durante el cruce

Cuando la pista era un pasadizo, la búsqueda empieza al detenerse Guybrush mientras la cámara se desplaza. Se conserva la salida si sigue siendo accesible al sustituir la otra mitad. La [prueba del planificador](research/laberinto.md#búsqueda-durante-el-cruce) comprueba 60 cruces y 80 secuencias de entrega y giro con el intérprete original. Queda medir qué turnos están libres en una partida completa.

Windows superó las 20 pruebas. Los dos recorridos mantienen las salas de 0.62.176. La ruta de Herman tarda 1.344 pasos más en llegar al acantilado y la de la tripulación 807 más. El jugador automático ahora sigue cinco cruces consecutivos y vuelve a comprobar el rótulo del paso cuando la cabeza apunta al fondo junto a la unión. Coinciden los tiempos entre Windows y web con VGA y EGA. Se verificaron las 58 entradas al laberinto.

## 0.62.176 · Pasos breves durante el giro del navegante

Si Guybrush vuelve a caminar y se detiene antes de que termine el giro, la cabeza mantiene el rumbo que estaba calculando. La indicación hablada y la animación conservan ese rumbo al recargar la partida. La [comparación con DOS](research/laberinto.md#reorientación-después-de-andar) abarca 108 secuencias y 4.908 ciclos en dos órdenes de ejecución.

Windows superó las 20 pruebas. Los dos recorridos mantienen las salas de 0.62.175 y acumulan cinco pasos más desde el acantilado hasta el final. Coinciden los tiempos entre Windows y web con VGA y EGA. Se verificaron las 58 entradas al laberinto.

## 0.62.175 · La cabeza del navegante al cambiar de rumbo

La cabeza puede seguir en la postura de marcha o pasar a la de búsqueda según cuándo lea la dirección. La partida conserva esa espera. El [ensayo de reorientación](research/laberinto.md#reorientación-después-de-andar) coteja con DOS el rumbo y la última orden de animación en 2.348 ciclos. Se estima el orden de los guiones según cuándo se equipa la cabeza. Falta verificarlo durante los cruces y comparar las imágenes con DOS.

Windows superó las 20 pruebas. Ambos finales mantienen las salas y tiempos de 0.62.174. Coinciden los recorridos de Windows y web con VGA y EGA. Se verificaron las 58 entradas al laberinto.

## 0.62.174 · El navegante vuelve a orientarse al parar

Si Guybrush vuelve a caminar después de recibir una indicación, la cabeza espera a que se detenga y calcula el rumbo desde la nueva posición. La [prueba del planificador](research/laberinto.md#reorientación-después-de-andar) coteja 48 secuencias en dos órdenes de ejecución y 2.348 ciclos de rumbo. Queda contrastar la animación visible durante la marcha en ambos órdenes.

Windows superó las 20 pruebas. Los dos recorridos llegan al acantilado cinco pasos después que en 0.62.173 y mantienen el orden de salas. Las ubicaciones y los ciclos coinciden entre Windows y web con VGA y EGA. Se comprobaron las 58 entradas al laberinto.

## 0.62.173 · Dirección de la cabeza en las curvas

El [actor 11](research/laberinto.md#tres-ciclos-del-actor-11) usa la escala del suelo y los bordes comunes entre zonas en sus tres primeros pasos. Desde (422,53) hacia la cueva 510 la cabeza señala a la derecha. Se compararon 693 posiciones y 231 orientaciones con la edición DOS. La prueba de cámara comprueba los píxeles de tres perfiles.

Windows superó las 20 pruebas. Ambos recorridos mantienen el orden de salas y los tiempos de 0.62.172 en Windows y web con VGA y EGA. Se comprobaron las 58 entradas al laberinto y los 2.636 ciclos de la sonda de salidas.

## 0.62.172 · Elección de la salida y giro del navegante

La [prueba del planificador](research/laberinto.md#entrega-de-la-salida-y-giro) cubre 80 secuencias de los guiones 206, 207 y 208. La cabeza espera a leer el destino y completar el giro antes de indicar el rumbo. La partida conserva ambas esperas por separado. Queda verificar el orden de los turnos tras cambiar de mitad.

Windows superó las 20 pruebas. Coinciden los ciclos y salas en Windows y web con VGA y EGA. Se verificaron 58 entradas y ambos finales. Frente a 0.62.171 el recorrido llega al acantilado 337 pasos después con Herman y 312 con la tripulación, sin cambiar el orden de salas.

## 0.62.171 · Consultar la cabeza durante la búsqueda

La [primera explicación](research/laberinto.md#primera-explicación-y-consulta-manual) se solicita desde el séptimo ciclo cuando ya hay una dirección. Mirar antes devuelve la respuesta de confusión. Una entrada elegida mientras el guía aún busca no cuenta como acierto. El ensayo DOS verificó 39 casos del planificador y cinco respuestas del inventario.

Windows superó las 20 pruebas. Los dos recorridos conservan el orden de salas y tardan cinco pasos más que en 0.62.170. Las ubicaciones y los ciclos coinciden entre Windows y web con VGA y EGA. Se comprobaron las 58 entradas al laberinto y los 2.636 ciclos aislados de marcha.

## 0.62.170 · Marcha del actor auxiliar en el laberinto

La [sonda de la guía](research/laberinto.md#comparación-de-la-sonda-con-el-motor) recorre las zonas con velocidad (255,255) y conserva la orientación entre intentos. El tiempo de marcha retrasa la indicación visual y se guarda con la partida. La comparación aislada cubre 912 órdenes y 2.636 ciclos. Falta medir la espera entre guiones durante una partida DOS.

Windows superó las 20 pruebas. Coinciden los ciclos entre Windows y web con VGA y EGA. Para distinguir la búsqueda del giro de fondo, el recorrido visual espera un perfil estable. Respecto a 0.62.169 llega al acantilado 251 pasos después con Herman y 246 con la tripulación, sin cambiar las salas visitadas.

## 0.62.169 · Rutas entre zonas de las catacumbas

La [tabla de rutas](research/laberinto.md#reconstrucción-de-rutas) se reconstruye usando bordes comunes y priorizando el menor índice entre zonas a la misma distancia. En la combinación de piezas 3 y 12, los caminos desde 18 hacia 50 o 57 pasan por 19 y el camino de 50 a 18 pasa por 49.

Coinciden los 6.004 primeros pasos entre zonas distintas de las 30 combinaciones. La [sonda aislada](research/laberinto.md#marcha-aislada-de-la-sonda-de-ls-208) registró 2.636 ciclos en 912 ejecuciones originales. Queda reproducir estos tiempos en el motor. Windows superó las 20 pruebas y ambos recorridos principales conservan las mismas salas y ciclos en Windows y web con VGA y EGA.

## 0.62.168 · Alcance de las salidas de las catacumbas

El [filtro de salidas](research/laberinto.md#alcance-de-las-salidas) aplica el límite estricto de ocho píxeles en ambos ejes. Los pasos entre pantallas se comprueban antes de extender el recorrido para cambiar de mitad. La prueba incluye 289 posiciones alrededor del límite.

Coinciden las 11.956 proyecciones de bordes y los 124 puntos de salida de 30 combinaciones con la rutina DOS. De ellos, 112 superan la prueba de distancia. Queda medir el recorrido efectivo del actor 9. Windows superó las 20 pruebas y ambos finales conservan las mismas salas y ciclos en Windows y web con VGA y EGA.

## 0.62.167 · Alcance de los objetos del laberinto

SC 2 permite actuar a 16 píxeles en ambos ejes a la vez. Se usa el punto de acceso ajustado al suelo y se conserva la excepción de los objetos que permiten caminar al cursor. La [comprobación de la rutina original](research/laberinto.md#alcance-de-los-detalles) cubre 4.225 posiciones.

Windows superó las 20 pruebas. Los dos recorridos principales conservan las mismas salas y ciclos que en 0.62.166 en Windows y web con VGA y EGA. Se verificaron 58 entradas al laberinto. Queda comparar la marcha y la espera de los actores auxiliares al elegir puertas.

## 0.62.166 · Los seis órdenes de reclutamiento

La [prueba de tripulaciones](docs/motor.md#seis-órdenes-de-reclutamiento) juega doce partidas desde el mirador hasta el desenlace sin saltos de depuración. Reclutar primero a Meathook cubre la entrada al interludio del barco desde la costa. Se comprueba la vuelta al mapa o a la calle alta según el primer recluta.

Windows superó las 20 pruebas. Para cada modo gráfico se verificaron 12 partidas, 36 recargas y 3.042 cambios de sala con 179 conexiones distintas. Los eventos y los ciclos coinciden entre Windows y Chromium en VGA y EGA. En la ruta habitual de la tripulación la prueba llega al astillero 1.473 pasos antes al evitar un clic ignorado durante la marcha automática. El código de juego no cambió.

El recorrido de prueba espera a que termine el trayecto automático desde casa de Carla antes de guardar. La partida principal sigue sin cargar esas copias.

## 0.62.165 · Escape durante la excavación

Se eliminó una espera de un ciclo si la cámara ya había llegado a su destino. La [prueba de interrupciones](research/cartelas.md#escape-durante-la-excavación) compara 443 puntos de la secuencia con el planificador de DOS. El encuadre y la pose coinciden en los 10.201 ciclos de regreso, con pulsaciones repetidas hasta la entrega.

Windows superó las 19 pruebas. Chromium verificó la entrega normal y los saltos con la cámara centrada, durante la primera cartela y con dos pulsaciones en pleno barrido. Los 503 cambios de sala y sus ciclos coinciden entre Windows y web en VGA y EGA y con la versión anterior.

La medición utiliza el ritmo inicial de lectura y entradas en los límites de ciclo.

## 0.62.164 · Primer plano del agujero

La excavación usa las máscaras de los dos objetos de la sala y sincroniza la boca con el reloj de las frases. La [comparación del sector del agujero](research/cartelas.md#primer-plano-del-agujero) verifica la cámara durante 443 ciclos y 2.401.152 píxeles RGB en los 360 ciclos que muestran la zona.

Windows superó las 19 pruebas. Las capas de la pala y los 25 eventos de la excavación siguen coincidiendo con DOS. Chromium verificó la entrega de la camiseta con y sin Escape. Los 503 cambios de sala de ambos finales y sus ciclos coinciden entre Windows y web en VGA y EGA y con la versión anterior.

Queda contrastar el salto de la excavación en mitad de los barridos.

## 0.62.163 · Capas y sonido de la pala

La [prueba del traje 43](research/cartelas.md#capas-y-sonido-de-la-pala) detectó que el original asigna dos sonidos al personaje pero el traje nunca pide reproducirlos. Se retiraron los golpes añadidos y se corrigió la capa que seguía visible al terminar la acción 8. Los efectos siguen disponibles para modificar el juego.

Windows superó las 19 pruebas. Las capas y solicitudes coinciden con DOS en 269 ciclos del traje 43. Chromium verificó la excavación con y sin Escape, los postes, el cañón y la salida del agua. Se corrigió el origen reflejado de la prueba de salida del agua de acuerdo con la rutina VGA. Los 503 cambios de sala y sus ciclos coinciden entre Windows y web en VGA y EGA y con la versión anterior.

Queda comparar los píxeles del borde del agujero durante la excavación.

## 0.62.162 · Excavación del tesoro

La [escena del tesoro](research/cartelas.md#excavación-del-tesoro) usa los ciclos de LS 200 para sus cuatro barridos, las ocho intervenciones y las poses. Las dos cartelas heredan la fila 8 de SC 7. A la velocidad inicial, la camiseta se recoge en el ciclo 443 desde la primera frase.

Los 25 eventos medidos coinciden con la sonda de DOS. Windows superó las 19 pruebas. Chromium comprobó los rótulos, los dos efectos y la entrega de la camiseta con y sin Escape. Los 503 cambios de sala de ambos finales y sus ciclos coinciden entre Windows y web en VGA y EGA y con la versión anterior.

Queda medir el instante audible de los dos efectos de la pala.

## 0.62.161 · Mensajes y desplazamiento de cámara

La conversación general del muelle, el callejón y el tesoro espera a que se estabilice la vista. Si cambia la franja, el motor retira el mensaje visible y conserva el tiempo de la página siguiente. El [contraste de cámara y texto](research/camara_actor.md#texto-durante-el-seguimiento) coincide en 10.852 ciclos.

Windows superó las 19 pruebas, incluida la recarga durante el desplazamiento. Chromium verificó el muelle, la iluminación, el callejón y el tesoro. Los 503 cambios de sala y sus ciclos coinciden en ambos finales entre Windows y web en VGA y EGA y con la versión anterior.

Queda contrastar los mensajes durante las panorámicas dirigidas.

## 0.62.160 · Texto sobre los personajes de Mêlée

El mirador y varias conversaciones del muelle y las calles calculan el espacio disponible desde la posición del personaje en pantalla. El [ensayo frente a DOS](research/presentacion.md#posición-y-dibujo-del-texto-de-los-actores) verifica 112 casos con 139 líneas y 33.455 píxeles de tinta, incluido el salto explícito de la oferta del mapa.

Windows superó las 19 pruebas. Chromium verificó las 25 páginas del saludo, las velocidades de lectura, la iluminación y el recorrido del muelle. Los 503 cambios de sala de ambos finales y sus ciclos coinciden entre Windows y web en VGA y EGA y con la versión anterior.

Queda medir la visibilidad de los diálogos durante los desplazamientos de cámara.

## 0.62.159 · Cruces de personajes en Mêlée

El muelle y las calles alta y baja usan la altura de los pies para decidir el orden de dibujo. La [sonda de la rutina B83E](research/transeuntes.md#orden-de-dibujo) confirma 40.509 posiciones en 6.491 escenas, incluidos empates en los que interviene un tercer personaje.

Windows superó las 19 pruebas, incluida la superposición de Guybrush y el transeúnte en tres alturas. Chromium verificó el paseo del muelle, el tránsito de las dos calles, las puertas y el regreso por el arco. Los 503 cambios de sala de los dos finales mantienen los tiempos de 0.62.158 en Windows y web con las paletas VGA y EGA.

Queda comprobar cómo se superpone el texto al movimiento de los actores.

## 0.62.158 · Profundidad y escala del muelle

Se conserva la zona de la ruta al dibujar, pasar a reposo y cargar una partida en un borde. La [sonda VGA](research/marcha_sala.md#píxeles-y-profundidad) comprueba 277 rutas y 23.311 ciclos. Coinciden la zona, la escala, el plano y los 5.559.257 píxeles visibles de Guybrush. En los primeros 265 recorridos la zona anterior discrepaba en 472 ciclos sin cambiar los píxeles visibles.

Windows superó las 18 pruebas, incluida la recuperación de la zona al cargar partidas en un borde. Chromium comprobó la presentación, el transeúnte, el regreso al muelle y la música. Las dos partidas completas mantienen el orden y los tiempos de los 503 cambios de sala de 0.62.157 en Windows y web con las paletas VGA y EGA.

Queda comparar la composición con otros actores y con el texto sobre el muelle.

## 0.62.157 · Giro y última zancada del muelle

Se corrigió el fotograma que se muestra al girar y terminar un tramo en el mismo ciclo. Si Guybrush cambia de destino y sigue en la misma dirección, mantiene el ritmo de la zancada. La [sonda del muelle](research/marcha_sala.md) contrasta las capas del traje en 263 recorridos y prueba 6.840 cambios de destino en ambas direcciones del paseo.

Los cambios de destino coinciden con DOS en 627.891 ciclos y 634.731 selecciones de capa y celda. Windows superó las 18 pruebas. Chromium verificó la presentación, el regreso al muelle y el transeúnte. Las dos partidas completas conservan el orden y los tiempos de los 503 cambios de sala de 0.62.156 en Windows y web, tanto en VGA como en EGA.

Queda comprobar el dibujo del personaje tras aplicar la escala y las máscaras del muelle.

## 0.62.156 · Marcha del muelle

El muelle y el mirador comparten el cálculo de las rutas, el giro y la marcha a escala variable. En la sala 33 la [comparación con DOS](research/marcha_sala.md) coincide en 159 recorridos y 14.034 ciclos. El descenso inicial tarda 131 ciclos. Las pruebas del mirador mantienen las 460 órdenes de orientación y los 32.628 casos de interrupción sin diferencias.

Windows superó las 18 pruebas. En Chromium se verificaron la presentación, el transeúnte, el regreso al muelle y la música. Las dos rutas conservan las 87 ubicaciones y el orden de los 503 cambios de sala de 0.62.155. Los tiempos cambian con la nueva marcha y las esperas de las pruebas, y coinciden entre Windows y web con las paletas VGA y EGA.

Queda contrastar las interrupciones y el dibujo del personaje en las escaleras del muelle.

## 0.62.155 · Seguimiento en el muelle

La [cámara del muelle](research/camara_actor.md#muelle) deja caminar a Guybrush entre las columnas 10 y 30 antes de empezar a seguirlo. La partida conserva el encuadre, el seguimiento y la espera hasta el siguiente desplazamiento. Al volver del embarcadero se aplican los límites de la entrada correspondiente.

Los 213.696 estados de seguimiento del muelle coinciden con la rutina de DOS. Windows superó las 18 pruebas. Chromium verificó el guardado y la carga, la música, el transeúnte y el regreso al mirador. Los 503 cambios de sala con sus ciclos coinciden entre Windows y web en VGA y EGA. Se conserva el orden de las salas de 0.62.154, con diferencias de tiempo al ajustar los recorridos a la nueva cámara.

Queda medir la cámara en las calles y la velocidad de los recorridos del muelle.

## 0.62.154 · Entradas al mirador y alcance de la 1.0.0

El [objetivo de la 1.0.0](docs/objetivo.md) abarca el juego y el motor. El editor visual se conserva como herramienta opcional sin condicionar el lanzamiento. Los recursos y el código deben seguir siendo modificables.

Al volver desde el mapa o el muelle, Guybrush empieza mirando en la dirección opuesta a la del objeto de entrada. El inspector identifica el acceso 494 o 496. La [prueba de regreso](research/presentacion.md#regreso-al-mirador) abarca la colocación y la marcha posterior.

Windows superó las 18 pruebas. Los 30 ciclos de marcha desde el muelle y los 32 desde el mapa coinciden con DOS en posición y orientación. Chromium verificó el regreso y las conversaciones con el vigía. Los 503 cambios de sala y sus tiempos coinciden entre Windows y web con ambas paletas y respecto a 0.62.153.

Queda contrastar las transiciones y la cámara al entrar en otras salas.

## 0.62.153 · Órdenes durante un giro

Al cambiar de destino durante una caminata o un giro en el mirador, se conservan los pasos del ciclo en curso. Repetir Mirar sobre el vigía ya no aplaza indefinidamente la respuesta. El guardado espera al final del giro aunque se haya cancelado la acción pendiente.

Se han comparado 3.340 órdenes durante un giro y 7.536 durante la marcha en tres momentos de cada ciclo, con 32.628 casos coincidentes. Windows superó las 18 pruebas, incluida la cancelación de la descripción mientras continúa el giro. Chromium verificó el saludo, los clics repetidos y las conversaciones del vigía. Los 503 cambios de sala y sus tiempos coinciden entre Windows y web con ambas paletas y respecto a 0.62.152.

Queda contrastar la entrada al mirador desde el muelle y desde el mapa.

## 0.62.152 · Orientación al llegar a los objetos del mirador

El motor espera al [giro del protagonista](research/presentacion.md#giro-al-llegar) antes de ejecutar la interacción. La introducción consulta la orientación de los objetos en la sala editable. El ensayo compara 460 órdenes y 4.854 ciclos con el original, incluida la duración de la espera.

Windows superó las 18 pruebas, incluida la media vuelta antes de mirar al vigía. Las 7.536 interrupciones de marcha conservan la posición y la orientación comprobadas. Chromium verificó el saludo, los clics repetidos, el regreso al mirador y el diálogo del vigía. Los 503 cambios de sala y sus tiempos coinciden entre Windows y web con ambas paletas y respecto a 0.62.151.

Queda comparar las órdenes recibidas mientras el personaje está girando.

## 0.62.151 · Cambios de destino durante la marcha

El mirador mantiene el movimiento al señalar el mismo destino o los pies del protagonista. La [prueba de desvíos](research/presentacion.md#interrupciones-de-la-marcha) compara también la orientación. Al detenerse sobre un punto de cruce se respeta el ciclo final sin desplazamiento que registra el original al emitir la misma coordenada dos veces.

Con 7.536 segundas órdenes coinciden posición y orientación durante 74.976 ciclos. Windows superó las 18 pruebas. Chromium confirmó que cien clics repetidos permiten alcanzar el destino y guardar. También se verificaron el regreso al mirador y el diálogo del vigía. Los 503 cambios de sala y sus tiempos coinciden entre Windows y web con ambas paletas y respecto a 0.62.150.

Queda contrastar las órdenes de marcha que fijan una orientación al llegar.

## 0.62.150 · Clics fuera del camino

El mirador resuelve las pendientes con divisiones enteras. La [prueba de destinos](research/presentacion.md#clics-fuera-del-camino) compara zona y punto. En 0.62.149 el ensayo aislado usaba los cruces nuevos pero al pulsar V el controlador de la aventura aún usaba la ruta anterior. Ahora comparte la marcha con la introducción y reinicia la zona al entrar, cargar o saltar desde depuración.

Coinciden 55.173 destinos en 83 salas y los 7.235 ciclos de 536 caminatas del mirador. Windows superó las 18 pruebas. Chromium confirmó el clic en la pendiente, el regreso desde el mapa y las conversaciones con el vigía. Los 503 cambios de sala y sus tiempos coinciden entre Windows y web con ambas paletas. Frente a 0.62.149 se conserva la secuencia de salas y la última transición de cada recorrido llega 69 pasos más tarde.

Queda contrastar las órdenes que interrumpen otra caminata y la orientación entre tramos.

## 0.62.149 · Cruces en el mirador

La introducción y la exploración con V calculan el [cruce de cada borde](research/presentacion.md#cruce-de-zonas) a partir de las zonas y la trayectoria. Se ha eliminado la excepción para la primera caminata. Los tramos consecutivos consultan la escala al cruzar el borde y una orden que termina al iniciar el último tramo conserva el ciclo de espera.

En 60 salas coinciden 12.304 consultas aisladas a C598 sobre 1.538 enlaces. La exploración del mirador reproduce las posiciones de 96 marchas durante 1.132 ciclos y la introducción conserva sus 216 pasos. Windows superó las 18 pruebas. Chromium confirmó el saludo y la exploración con V. Los 503 cambios de sala y sus tiempos coinciden en Windows y web con ambas paletas y respecto a 0.62.148.

Queda contrastar los clics fuera de los caminos y los cambios de destino en plena marcha.

## 0.62.148 · Parada en el camino del mirador

Guybrush va directamente a (257, 92) y cruza por (258, 91) después de la pausa. La [comparación de las cuatro órdenes](research/presentacion.md#caminatas-de-la-introducción) usa los puntos de paso que calcula DOS con los destinos de LS 203. Antes se comprobaba el avance con los tramos elegidos por el motor.

Los 216 pasos del mirador y los 876 ciclos del muelle coinciden con el original en las pruebas de marcha. Windows superó las 18 pruebas y Chromium verificó las 25 páginas del saludo, los saltos y la exploración. Los 503 cambios de sala coinciden en Windows y web con ambas paletas. Frente a 0.62.147 el título de la primera parte llega seis pasos más tarde en ambos recorridos, sin más cambios de duración.

Queda comprobar cómo se conserva la zona al caminar libremente cerca de una frontera.

## 0.62.147 · Destinatarios en la carpa

Al dar un objeto, el motor obtiene la zona de cada hermano de las capas del traje 27. El [ensayo del original](research/circo.md#selección-de-los-hermanos) obtiene 1.104 puntos seleccionables por hermano y comprueba que hablar y volver al reposo conserva la misma zona.

Windows superó las 18 pruebas, incluida la comparación de los 46.080 puntos. Chromium confirmó la negativa de Alfredo en (200, 93) y de Bill en (295, 138), la cacerola, el cobro y la compra del mapa. Los 503 cambios de sala y sus tiempos coinciden entre Windows y web en VGA y EGA y se mantienen respecto a 0.62.146.

Queda medir la detección de otros actores y la selección de puntos de paso del mirador.

## 0.62.146 · Respuesta del casco en la carpa

[El menú y la voz](research/circo.md#respuesta-del-casco) conservan el salto de línea y el tiempo de lectura de la respuesta afirmativa. Ambas líneas comparten una zona de 251 × 16 píxeles. El importador incluye las dos descripciones exteriores de la carpa para conservarlas al regenerar los textos.

Windows superó las 18 pruebas. Chromium confirmó el resaltado de ambas líneas, la selección en el borde, la cacerola, el cobro y la compra del mapa. Los 503 cambios de sala y sus tiempos coinciden en Windows y web con las dos paletas. Frente a 0.62.145 ambos recorridos salen de la carpa diez pasos más tarde.

Queda contrastar las zonas de los hermanos al entregar la cacerola y la selección de puntos de paso del mirador.

## 0.62.145 · Límites del puntero en los diálogos

El puente usa las posiciones de SC 32 y conserva en una línea el insulto de 316 píxeles. La fuente de diálogos vuelve a mostrar el símbolo ™ con el glifo 15. [El detector de DOS](research/reloj_guiones.md#límites-de-los-verbos-de-texto) confirma los bordes en 1.072 consultas de 67 rectángulos.

Windows superó las 18 pruebas. Chromium confirmó el borde del precio del peaje, el glifo de Mêlée™, la clase, el sonido y el guardado. Los 503 cambios de sala de los dos finales mantienen los tiempos anteriores en Windows y web con las dos paletas.

Queda comparar la respuesta de dos líneas del casco en la carpa y la selección de puntos de paso del mirador.

## 0.62.144 · Opciones visibles del maestro

Las opciones del gimnasio se colocan en filas de ocho píxeles desde la altura 145. [El ensayo de 17 menús](research/reloj_guiones.md#teclas-y-filas-del-gimnasio) registra las teclas consecutivas aunque se oculten respuestas. Se ofrece la pregunta sobre la Sword Master solo si Guybrush la conoce y la broma sobre la voz desaparece después de su primera aparición.

Windows superó las 18 pruebas. Chromium confirmó los píxeles de tres menús consecutivos, la elección con ratón, ambas cartelas, sonido y guardado. Los 503 cambios de sala de los dos finales mantienen los tiempos anteriores en Windows y web con las dos paletas.

Queda medir el límite del puntero en DOS y la selección de puntos de paso del mirador.

## 0.62.143 · Respuestas del maestro y pollo de goma

[SC 14 entrega la respuesta](research/reloj_guiones.md#entrega-de-la-respuesta-y-segunda-visita) dos ciclos después de la voz. Hasta entonces el maestro espera y el saldo no cambia. El pollo permite dos respuestas adicionales. La negativa a mostrar la espada se recuerda durante la visita y el pago se conserva al volver.

Windows superó las 18 pruebas. Chromium confirmó el gimnasio, ambas cartelas, sonido, guardado y migración. Los 503 cambios de sala y sus tiempos coinciden entre Windows y web en VGA y EGA. Se visitan las 87 ubicaciones. Cada recorrido necesitó un regreso menos a casa de Carla que en 0.62.142.

Queda comparar los atajos de teclado cuando se ocultan opciones y la selección de puntos de paso del mirador.

## 0.62.142 · Espera de respuestas en el gimnasio

[Los seis menús de SC 57](research/reloj_guiones.md#elecciones-del-gimnasio-y-estado-del-azar) avanzan el generador de azar cada ciclo de espera. Se conserva el estado al abandonar el gimnasio sin pagar. El ensayo continuo de la ruta de pago mantiene los seis ciclos por movimiento al pasar de la puerta a la clase con entradas y salidas de sala instrumentadas.

Windows superó las 18 pruebas. Chromium confirmó la clase, ambas cartelas, sonido, guardado y migración. Los 507 cambios de sala y sus tiempos coinciden entre Windows y web con las dos paletas. Frente a 0.62.141 cada recorrido añade dos regresos a casa de Carla y conserva el resto de la secuencia. Se visitan 87 de 87 ubicaciones.

Queda medir la entrega de las respuestas por SC 14 y los reintentos tras rechazar la clase.

## 0.62.141 · Ejercicios de espada desde la orden de abrir

[La prueba de la orden completa](research/reloj_guiones.md#desde-la-orden-de-abrir-hasta-los-ejercicios) muestra que la puerta, el control de los verbos y la orden dejan tres ranuras libres al iniciar la clase. El motor encadena los movimientos cada seis ciclos y conserva la pausa adicional del último. Los veinte ataques de la máquina duran doce segundos.

Coinciden 1.200 ciclos con las diez velocidades de texto en la distribución de tres ranuras anteriores libres. Windows superó las 18 pruebas. Chromium confirmó las cartelas, sonido, guardado y migración. Los 499 cambios de sala coinciden en Windows y web con ambas paletas. Frente a 0.62.139 se conserva la secuencia de salas y cambian tiempos desde la llegada a casa de Carla.

Queda comprobar la ocupación de las ranuras durante las elecciones y las cargas de sala en una ejecución continua.

## 0.62.140 · Comparación de la clase completa contra la máquina

[El ensayo de la serie](research/reloj_guiones.md#veinte-intercambios-con-la-máquina) recorre las diez velocidades de texto y tres distribuciones de ranuras. Las 30 series de DOS suman 600 ataques y 3.600 solicitudes de sonido. En la distribución con una ranura anterior libre coinciden los 1.400 ciclos con C++, incluidas las órdenes del maestro y las cuatro acciones de los dos trajes.

Windows superó las 18 pruebas. Los binarios del juego para Windows y web son idénticos a los de 0.62.139. El cambio añade una traza al ejecutable de pruebas.

Queda seguir las ranuras durante la conversación y el cambio de sala antes de la clase.

## 0.62.139 · Ritmo de la clase de esgrima

Los seis sonidos de cada movimiento se solicitan cada tres pasos. El alumno tarda cinco ciclos en desenvainar y espera un ciclo adicional al terminar el último ataque. [El ensayo del planificador](research/reloj_guiones.md) compara las siete esperas de la clase con dos órdenes de ejecución.

Windows superó las 18 pruebas. Chromium confirmó las dos cartelas, sonido y guardado. Los 499 cambios de sala y sus tiempos coinciden entre Windows y web con las dos paletas. Frente a 0.62.138 se conserva el orden de las salas y los tiempos cambian por primera vez al llegar a casa de Carla. Las órdenes del maestro y los duelos del camino comparten el generador de azar.

Queda medir el orden de las ranuras durante la clase y la selección de puntos de paso del mirador.

## 0.62.138 · Máquina de esgrima y salida del maestro

El maestro se aparta y sale con la velocidad de la sala 60. La máquina espera a que acaben el desplazamiento y la pregunta de Guybrush. [La prueba de las ruedas](research/ruedas.py) contrasta las marcas de sonido, las posiciones y las capas del traje 107 con la edición DOS.

Coinciden 26 posiciones, 210 celdas y nueve marcas de sonido. Windows superó las 18 pruebas. Chromium verificó la clase, las dos cartelas, sonido y guardado. Los 499 cambios de sala de ambos finales conservan sus tiempos en Windows y web con las dos paletas.

Queda comparar los intercambios de esgrima y la selección de puntos de paso del mirador.

## 0.62.137 · Entrada y salida del gimnasio durante la partida

La clase de esgrima carga la sala 60 y devuelve al alumno a la puerta 592 de la sala 43. [La marcha de entrada](research/gimnasio.md#entrada-en-la-sala-60) conserva las fracciones de movimiento de ambos actores. La puerta interior sigue sin aceptar órdenes durante las preguntas. F8 permite explorarla por separado.

Los recorridos visitan 87 de 87 ubicaciones sin depuración. Los 499 cambios de sala coinciden en Windows y web con las dos paletas. Windows superó las 18 pruebas. Chromium verificó ambas cartelas, sonido, guardado y migración desde ISLA 8, que carecía de los registros de azar de los duelos.

Queda comparar los movimientos posteriores de la máquina y la selección de puntos de paso del mirador.

## 0.62.136 · Inventario de guiones y órdenes invertidas

Los [1.649 bloques](research/cobertura.csv) tienen alguna revisión. De los 1.152 con instrucciones, 1.141 están vinculados parcialmente a C++ y 11 solo gestionan recursos. Los otros 497 contienen datos o una terminación. Este recuento no mide la equivalencia funcional.

Se sustituyó la respuesta directa de los objetos que se reenvían Usar por el contador de SC 2. [El ensayo de SC 13](research/sc13.md) confirma el reinicio tras 33 pasos a ritmo normal. Solo se activa en la prueba porque no se encontró una llamada que lo inicie al jugar.

El contraste de órdenes coincidió en 698 estados. Windows superó las 18 pruebas. Chromium conservó el orden del inventario al cargar. Los dos finales conservaron los 495 cambios de sala y sus tiempos en Windows y web con las dos paletas.

Queda comprobar las órdenes fuera de los siete objetos y la selección de puntos de paso del mirador.

## 0.62.135 · Movimiento con profundidad en el mirador

La introducción aplica la escala de la altura actual a la velocidad de cada tramo. [La comparación con DOS](research/profundidad.py) verifica las 42 tablas variables en 8.400 alturas del motor y del editor, además de los 210 pasos de las cuatro caminatas con la ruta del motor.

Windows superó las 17 pruebas. Chromium comprobó el editor de caminos y los dos modos de color. Las 25 páginas del mirador conservan los tiempos y los saltos de línea de DOS. Los 495 cambios de sala coinciden en Windows y web con las dos paletas. La introducción dura 69 pasos más que en 0.62.134 y el resto de intervalos se mantiene.

Queda contrastar la elección de puntos de paso del mirador con el planificador original y extender la marcha a otras salas.

## 0.62.134 · Entrega de la respuesta en el embarque

Guybrush termina su frase y pasan dos ciclos antes de la contestación. Los clics repetidos no eliminan la pausa. El generador sigue avanzando durante la voz y la espera. [La prueba de SC 14](research/elecciones_embarque.py) comprueba las cuatro opciones con cuatro duraciones de mensaje en el intérprete original.

Windows superó las 17 pruebas y Chromium reprodujo la travesía con música y efectos. Los 495 cambios de sala coinciden en Windows y web con las dos paletas. Frente a 0.62.133, ambos recorridos entran en el camarote 12 pasos más tarde y conservan el resto de intervalos.

Queda medir la asignación de ranuras en una partida de DOS y el escalado variable en otras salas.

## 0.62.133 · Espera de las elecciones y salto de la tripulación

[La comparación con DOS](research/elecciones_embarque.py) confirma las ocho respuestas y los dos bucles de espera. La cuarta respuesta a Carla omite el registro de salto, por lo que Esc mantiene la escena. El generador de la bodega continúa desde los menús del embarque.

Windows superó las 17 pruebas. Chromium mantuvo la cuarta respuesta al pulsar Esc y reprodujo la música de la travesía. Los 495 cambios de sala con sus ciclos coincidieron en ambos finales, tanto en VGA como en EGA, entre Windows y web.

Queda sincronizar SC 14 con la entrega de la respuesta y comprobar el escalado variable en otras salas.

## 0.62.132 · Tamaño de las compilaciones y llegada de la tripulación

Windows y web optimizan el tamaño del código en Release. Los datos gráficos comprimidos coinciden byte a byte con la versión anterior. Carla empieza a andar durante la última respuesta de Otis y Meathook entra mientras Carla habla del barco.

El EXE pasó de 9.490.944 a 9.148.416 bytes y el WASM de 6.863.041 a 6.434.746. Se verificaron 1.427 imágenes y 84 tablas EGA. Windows superó las 17 pruebas, incluidas las 16 combinaciones de respuestas. Chromium reprodujo los efectos y la música y mostró los mismos paneles con y sin salto. Los 495 cambios de sala con sus ciclos coinciden entre Windows y web en VGA y EGA.

Queda medir la espera de las dos elecciones en DOS y la escala variable de otras salas.

## 0.62.131 · El saludo de Stan y la presentación del barco

El saludo empieza mientras Guybrush se acerca. Los tres comentarios del barco usan el rótulo de la voz 255. La salpicadura se retira antes de la frase sobre el momento especial. La entrega del manual dura 18 pasos. [La comparación de texto](research/reloj_guiones.md#presentación-y-diálogos-del-embarque) mide las 49 páginas a las diez velocidades de lectura.

Coinciden con DOS las 490 mediciones de duración y saltos de línea del embarque y las 25 del mirador. Windows pasó las 17 pruebas y Chromium confirmó la travesía y las respuestas al saltar a Otis. Los 495 cambios de sala con sus ciclos coinciden entre Windows y web en VGA y EGA. En ambas partidas automatizadas se llega al camarote 251 pasos después que en 0.62.130 y el desfase permanece constante.

Queda comprobar la sincronización de las ramas de conversación al llegar Carla y la escala variable de otras salas.

## 0.62.130 · Gestos de conversación durante la marcha

El embarque mantiene un reloj de conversación por personaje. La animación sigue avanzando bajo las capas ocultas y recupera las que se reanudan al detenerse. La [sonda de conversación](research/pasos.md#conversación-durante-la-marcha) alterna el inicio y el fin del habla con la marcha en el muelle.

La prueba de conversación coincidió con DOS en 260 marchas, 4.380 ciclos y 5.191 celdas. Se repitieron también las 52 marchas sin diálogo y los 753 tramos. Windows pasó las 17 pruebas y Chromium confirmó la travesía y las respuestas de Otis. Los 495 cambios de sala y sus ciclos coinciden entre Windows y web en VGA y EGA y con 0.62.129.

Queda contrastar el momento de cada orden de conversación en la ejecución completa del guion y el movimiento con escala variable en otras salas.

## 0.62.129 · Animaciones del embarque

Los cinco personajes del embarque avanzan el dibujo de marcha una vez por ciclo. La secuencia se reinicia al girar y continúa al cruzar una zona sin cambiar de dirección. El generador de recursos distingue una orden de pausa de la eliminación de una capa. La [sonda de trajes](research/pasos.md#capas-durante-la-marcha) comprueba las capas elegidas por el dibujante.

Las 1.000 celdas dibujadas coinciden con DOS en 876 ciclos de 52 marchas. También se verificaron los 6.693 pasos de la prueba de tramos. Windows pasó las 17 pruebas y Chromium confirmó la travesía con y sin salto. Los 495 cambios de sala y sus ciclos coinciden entre Windows y web en VGA y EGA y con 0.62.128.

Queda comprobar las acciones de conversación superpuestas a la marcha y la escala variable de otras salas.

## 0.62.128 · Cruces y giros del muelle

[La comparación de marchas](research/pasos.md#cruces-y-giros-del-muelle) sigue las zonas del muelle y conserva la excepción de Stan. Al cruzar una frontera el personaje puede completar un tramo y dar el primer paso del siguiente en el mismo ciclo. La media vuelta horizontal pasa por la vista frontal.

La sonda de DOS y la prueba de Windows coincidieron en 876 ciclos de 52 marchas. También pasaron los 6.693 pasos de la prueba de tramos y las 17 pruebas de Windows. Chromium confirmó la travesía y las respuestas de Otis. Los 495 cambios de sala con sus ciclos coinciden entre Windows y web en VGA y EGA. Ambas partidas llegan al camarote tres pasos antes que en 0.62.127 y conservan la diferencia hasta el final.

Queda comprobar el inicio de la animación de marcha con los trajes cargados y la escala variable de otras salas.

## 0.62.127 · Movimiento de los cinco personajes del embarque

La [comparación de trayectorias](research/pasos.md) contrasta las velocidades, posiciones y fracciones de píxel del cálculo en C++ con el original. Otis llega a X 168 y Carla a (118,121). La posición de Otis en X 169 y la orden de cambiar a la pose 8 del casco pertenecen exclusivamente a la rama del salto. Esto corrige la interpretación de 0.62.126.

La sonda de movimiento coincidió con DOS en 6.693 pasos de 753 tramos. Windows pasó las 17 pruebas. Chromium confirmó el mismo panel de respuestas al saltar y al dejar avanzar la escena, la música, la bandera y la narración. Windows y web coinciden en los 495 cambios de sala en VGA y EGA. En ambas partidas automatizadas se llega al camarote 85 pasos después que en 0.62.126 y el desfase permanece constante.

Queda comprobar los cambios de zona, giros y arranque de animaciones antes de extender el movimiento a otras salas.

## 0.62.126 · Despedida de Stan y regreso de Otis

Las despedidas de Stan se suceden después de 4, 5, 4 y 4 ciclos. La entrega del manual espera tanto el regreso del vendedor como el final del mensaje. Otis entra durante la queja de Guybrush y el casco cambia de pose al terminar el saludo. [La comparación con LS 200](research/zarpar.py) cubre los movimientos, esperas y actores de 040F a 05B1.

Windows pasó las 17 pruebas. Chromium mostró el mismo panel de respuestas de Otis con y sin Esc y verificó la travesía. Los 495 cambios de sala con sus ciclos coinciden entre Windows y web en VGA y EGA. En ambos recorridos automatizados se llega al camarote 92 pasos después que en 0.62.125 y se conserva la diferencia hasta el final.

Queda contrastar las velocidades y las posiciones intermedias de los actores con DOS.

## 0.62.125 · Entrega del barco

El casco se mueve después de la pregunta de Stan. Los efectos 15 y 16 se relevan antes de que los personajes vuelvan a mirarse. La pausa se puede saltar con Esc. [La prueba de referencia](research/zarpar.py) verifica las instrucciones y compara también las cuatro frases de la entrada a la bodega con las fuentes editables.

Windows superó las 17 pruebas. Chromium confirmó el sonido, el silencio al saltar a Otis, el título musical, los cinco fotogramas de la bandera y la narración. La prueba usa el origen reflejado corregido en 0.62.118. Los 495 cambios de sala con sus ciclos coinciden entre Windows y web en VGA y EGA. Respecto a 0.62.124, ambas rutas añaden 80 pasos al llegar al camarote y conservan ese desfase hasta el final.

Queda medir el movimiento de Stan y la cadencia de sus despedidas en la sala 83.

## 0.62.124 · Prioridad y reloj común de los efectos

Los grupos de efectos comparten el reloj de modulación. Durante la reproducción de una partitura se descartan los efectos pendientes al generar el audio, como en la [rama AdLib](research/audio_ad.md#prioridad-y-reloj-compartido). La sonda de DOS comprueba las 4.900 parejas ordenadas de efectos y las 1.400 combinaciones de partitura y efecto.

Las 4.900 parejas coinciden con DOS. Windows superó las 17 pruebas. Chromium confirmó el audio de la cocina, el muelle, el despacho, el retrato y la polea. La prueba del despacho lee las banderas antes del orden opcional del inventario. Los 495 cambios de sala con sus ciclos coinciden entre Windows y web en VGA y EGA y con 0.62.123.

Queda contrastar la señal FM con una grabación de referencia y medir los cambios de música dentro de un bloque de audio.

## 0.62.123 · Modulación y duración de los efectos AdLib

El motor reproduce la progresión entera de tono, volumen y realimentación del controlador DOS. Se corrigieron los tiempos de inicio y fin, las pausas aleatorias compartidas y los reinicios de modulación. La [sonda de los puertos AdLib](research/audio_ad.md) cotejó 19.079 actualizaciones de los 70 efectos. En 61 se comprobó el final. En los nueve que continuaban se revisaron las primeras 1.200 actualizaciones.

Windows superó las 17 pruebas. Chromium detectó señal durante ambos cruces de la polea y comprobó los efectos de la excavación y la cocina. Los 495 cambios de sala y sus ciclos coinciden entre Windows y web en VGA y EGA y con 0.62.122.

Queda comparar la síntesis con una señal de referencia y probar interrupciones y mezclas entre grupos.

## 0.62.122 · Seguimiento en el callejón y el tesoro

La cámara conserva el encuadre mientras Guybrush se mantiene en las franjas 10 a 30. Al rebasarlas lo sigue en pasos de ocho píxeles. En ambas salas el guardado conserva la posición y la espera hasta el siguiente movimiento. Se corrigieron también los cuatro desplazamientos de la excavación.

El [contraste de cámara](research/camara_actor.md) cubre 25.568 estados de seguimiento y 268 muestras de desplazamientos ordenados, incluida la salida de la espera. Se verificó la carga de partidas anteriores en el tesoro.

Windows superó las 17 pruebas. Chromium confirmó el umbral entre X 247 y X 248, la recarga, el callejón y la excavación completa y con Escape. Se corrigió la comprobación de rótulos para utilizar la fuente 4 y su contorno. Los 495 cambios de sala y sus ciclos coinciden entre Windows y web en VGA y EGA y con 0.62.121.

Queda comprobar el seguimiento en las demás salas anchas y comparar el audio de la polea.

## 0.62.121 · Cámara del laberinto

Se midió el [desplazamiento de la sala 39](research/laberinto.md#reloj-de-la-cámara) en las dos direcciones. La cámara avanza ocho píxeles por ciclo durante 40 ciclos. Cada cruce ocupa 120 pasos del motor a 30 Hz, frente a los 20 anteriores. El editor local y C++ coinciden en 626 fotogramas con y sin el navegante.

Se cotejaron 162 cruces guiados con las trazas de cámara. Windows superó las 17 pruebas. Chromium confirmó el desplazamiento, la carga y el modo EGA. Los 495 cambios de sala y sus tiempos coinciden entre Windows y web en VGA y EGA. En cada final, los cinco cruces añaden 500 pasos respecto a 0.62.120. Las demás duraciones se mantienen.

Queda medir el seguimiento automático en otras salas y comparar el audio de la polea.

## 0.62.120 · Colores de los personajes con el fondo apagado

En el muelle, F8 → L apaga el fondo y conserva los colores de Guybrush. Se eliminó la conversión a gris y negro al comprobar la [rutina VGA](research/escalado.md#iluminación-vga). La aventura usa el valor 11 en las entradas identificadas. Los demás valores se ensayan en depuración.

La comparación cubre 1.280 dibujos adicionales con las 16 combinaciones de luz y dos paletas. La sonda también registra un fallo de escritura de DOS cuando se borra una franja con máscara de texto parcial. El motor mantiene el texto dentro del lienzo.

Las firmas de 5.760 dibujos coinciden con DOS. Windows superó las 17 pruebas. Chromium confirmó 11 colores conservados en el muelle, el control táctil, EGA y la polea. Los dos finales coinciden en los 495 cambios de sala y sus ciclos entre Windows y web en VGA y EGA y con 0.62.119.

Queda comparar la cámara en movimiento con DOS y verificar el audio de la polea.

## 0.62.119 · Recorte de los trajes en los bordes

El motor y el editor reproducen el [recorte de columnas](research/escalado.md#recorte-y-máscaras) al entrar o salir de pantalla. Se comprobó qué partes del personaje ocultan el texto y el plano seleccionado cuando otro plano está completamente opaco. El editor coincide con el motor en 2.040 siluetas de F7 y 226 fotogramas de la cámara del laberinto.

Las firmas de 4.480 dibujos coinciden con la rutina original. Windows superó las 17 pruebas. Chromium comprobó la iglesia, el vuelo, la polea y EGA. Los 495 cambios de sala con sus ciclos coinciden entre Windows y web en VGA y EGA y con 0.62.118.

Queda cotejar las variaciones de iluminación y los casos de cámara en movimiento con DOS.

## 0.62.118 · Escalado de trajes por umbrales

El motor y el editor usan el [muestreo de la edición DOS](research/escalado.md). Se corrigieron el origen de los trajes reflejados, la superposición de columnas y las dos excepciones al reflejo (47 y 107). La prueba de recorrido reconoce los perfiles del navegante teniendo en cuenta la posición del brazo en el dibujo.

El editor y F7 coinciden en 2.040 siluetas del protagonista. La cámara del laberinto coincide en 226 fotogramas. Chromium comprobó la iglesia, el vuelo, la campanilla, el tendero, la polea y la salida EGA.

Las firmas de 2.040 dibujos sintéticos y 120 dibujos del traje 36 coinciden con la rutina original. Windows superó las 17 pruebas. Los 495 cambios de sala con sus ciclos coinciden entre Windows y web en VGA y EGA y con 0.62.117.

Falta comparar el recorte en los bordes de la pantalla y la superposición de dos planos con DOS.

## 0.62.117 · Desplazamiento entre capas de un traje

El generador conserva los campos dx y dy en las celdas. El juego, F7 y el editor aplican la suma de las capas visibles antes de reflejar o escalar el dibujo. La composición de los perros de la mansión usa la misma regla con sus pistas independientes.

Chromium comprobó el traje 0036 y una copia temporal con desplazamiento horizontal. La prueba compara el lienzo con la composición de los PNG, el área seleccionable con los píxeles visibles y el marcador con la capa desplazada. También verifica el arrastre y su reversión. Se comprobó la exportación de una escena de prueba y su ejecución en F7.

Windows superó las 16 pruebas. Los 226 fotogramas de la cámara del laberinto coinciden entre el editor y C++. Chromium verificó el cruce en ambos sentidos y la recarga desde el poste lejano. Los 495 cambios de sala con sus ciclos coinciden entre Windows y web en VGA y EGA y con 0.62.116.

Falta cotejar el escalado final y la oclusión con capturas DOS en las escenas afectadas.

## 0.62.116 · Animación del enganche y del cruce

Se ajustó la cadencia de los trajes 35 y 36. La pose de reposo se inicia al alcanzar el extremo, tres pasos antes de detener el efecto 10. La [sonda del cruce](research/postes.md#animación-y-sonidos) contrasta 107 ciclos en ambos sentidos, las órdenes de los efectos 10 y 12 y las imágenes de los dos atlas con DISK05.LEC.

Windows superó las 16 pruebas. Chromium confirmó el cruce en ambos sentidos, la puerta y la recarga desde el poste lejano. Los 495 cambios de sala con sus ciclos coinciden entre Windows y web en VGA y EGA y con 0.62.115.

Queda aplicar los desplazamientos acumulados de capa en el motor y el editor, y contrastar el sonido que se escucha en DOS.

## 0.62.115 · Trayecto de la polea

La marcha del traje 36 sigue los seis tramos del mapa editable de la sala 48. La [sonda de LS 203](research/postes.md#movimiento-del-traje-36) registró 35 ciclos de ida y 40 de vuelta. La escala se mantiene en 40 al acercarse a la casa y varía en las tres zonas cercanas a la playa. Las muestras solo se usan en las pruebas.

Windows superó las 16 pruebas. Se cotejaron las 75 posiciones, zonas y escalas con el movimiento original. Chromium comprobó ambos sentidos y la recarga desde el poste lejano. Los 495 cambios de sala y sus ciclos coinciden entre Windows y web en VGA y EGA. La prueba de cada final reserva 120 pasos adicionales por cruce respecto a 0.62.114.

Queda contrastar la animación del traje y el audio con una partida DOS.

## 0.62.114 · Cadencia de la costa de los postes

El [ensayo de la sala 48](research/postes.md#reloj-de-la-sala-48) comprobó 16 cambios de registros en 32 ciclos con el despachador original. La paleta cambia cada seis pasos del motor. Se ajustaron las esperas al subir, bajar, enganchar la polea, llegar al extremo y volver de la casa. Los sonidos de la polea cambian al llegar, antes de la pausa.

Windows superó 16 de 16 pruebas. Se verificaron los fotogramas de subida y bajada en ambas orillas, las seis pisadas y las órdenes de sonido al llegar. Chromium comprobó el cruce, las partidas guardadas y la puerta. Los 495 cambios de sala y sus ciclos coinciden entre Windows y web en VGA y EGA. Respecto a 0.62.113 se mantienen las salas en el mismo orden y 274 transiciones se producen 50 pasos más tarde.

El desplazamiento por el cable conserva la interpolación de 29 pasos, aún sin cotejar con el original.

## 0.62.113 · Colores EGA de los postes y las flores

La sala 48 activa el resaltado de inventario y los cambios de registro de LS 200 en EGA. El claro 215 modifica las dos tintas de los pétalos sin afectar a los otros claros. El editor de Colores compone las diez capas del claro en el orden de la sala.

Se cotejaron las escrituras de la rutina original en el puerto 03C0. Chromium verificó el resaltado en la costa y los 162 píxeles de los pétalos al pasar de 202 a 215 y regresar a 202. Windows superó 16 de 16 pruebas. Los 495 cambios de sala con sus ciclos coinciden en VGA y EGA entre Windows y web y con 0.62.112.

El ritmo de cuatro pasos por fase conserva la conversión anterior de las dos cesiones de guion. Falta medir su duración en DOS.

## 0.62.112 · Salida EGA durante la partida

F10 permite alternar la imagen VGA con el tramado de dos puntos durante el juego. La web incluye un botón equivalente. Se mantienen los clics lógicos de 320 × 200 y se presenta una textura de 640 × 200 en EGA.

La prueba del mirador cotejó 56 pasos con 4.205 píxeles de personaje tapados y 16.443 visibles en Windows y WebAssembly. Chromium verificó el fondo, el traje, F10, el botón de vídeo y el guardado después de caminar en ambos modos. Windows superó 16 de 16 pruebas. VGA y EGA conservaron los 495 cambios de sala con sus ciclos en las dos partidas y plataformas. El bloque gráfico comprimido pasó de 2.345.277 a 2.357.047 bytes y superó 91 casos de descompresión.

Los fondos RGB propios conservan sus colores. La paleta de 16 tintas es aproximada y quedan pendientes los cambios de registro específicos del modo 14.

## 0.62.111 · Tramas EGA de los fondos

La vista de Colores convierte cada índice en un par de puntos y cambia su orden entre filas. Las 83 tablas de las salas están en `assets/ega.json`. El [ensayo de arranque de aquella versión](https://github.com/fidow/isla-engine/blob/b8e7a4ce0410007238b1f5598b100ab57dfe2835/research/ega.md) distingue la selección EGA de la prueba de las sustituciones del modo 4.

Se comprobaron 252 configuraciones de argumentos y detección, 220 comparaciones de la variable 49 y el orden de los dos puntos para 21.248 entradas SP. Chromium verificó ambas filas y la consulta móvil. Windows superó las 14 pruebas. Los binarios de Windows y web conservan los mismos bytes que en 0.62.110.

La vista EGA se limita al fondo fijo del editor y emplea una paleta RGB aproximada.

## 0.62.110 · Vista previa del convertidor VGA

El editor de Colores ofrece una simulación opcional de seis bits por canal y una lectura de cualquier índice del fondo. La [prueba del ejecutable](research/dac-vga.md) contrasta las escrituras completas e incrementales con los datos del proyecto.

Se cotejaron 21.248 entradas de 83 paletas y 188 cambios incrementales de prueba. En Chromium se comprobaron las 256 tintas de cada paleta, las sustituciones, el guardado y la vista móvil. Windows superó las 14 pruebas.

La expansión proporcional a RGB moderno solo se aplica en el editor. Los archivos del juego mantienen sus colores.

## 0.62.109 · Escala de Guybrush en Caminos

La vista de rutas y la cámara del laberinto comparten el cálculo de las coordenadas de cada píxel. Al reducir una figura, cada capa se coloca y se muestrea con las mismas divisiones enteras que en Screen::draw.

Se probaron 255 escalas y cuatro orientaciones alternando marcha y reposo. Chromium, Windows y WebAssembly dieron las mismas firmas para la serie sin recorte (fd7795e4) y la serie con el plano a partir de x=220 (9332bf28). Pasaron las pruebas del editor de caminos, del laberinto y de fondos, además de las 14 pruebas de Windows. Los paquetes de Windows y web conservan el contenido de 0.62.108.

La comparación mide la silueta y el recorte. No mide la equivalencia de las paletas con DOS.

## 0.62.108 · Arrastre desde la silueta

En Animaciones se puede agarrar un personaje por su parte visible. El editor consulta la transparencia de las capas del último fotograma mostrado en orden inverso de dibujo y descarta las zonas cubiertas por el plano elegido.

Las siluetas completa y recortada de Leo dieron las mismas firmas en Chromium, Windows y WebAssembly sobre 320 × 144 posiciones. Quedaron 275 píxeles visibles y 194 tapados. Se probó también el reflejo hacia la izquierda, el arrastre y la selección entre dos personajes superpuestos. Windows superó las 14 pruebas y los binarios de juego de Windows y web coinciden byte a byte con 0.62.107.

La cruz de los pies sigue disponible para mover un personaje oculto desde la lista.

## 0.62.107 · Profundidad y selección de personajes

El editor de Animaciones permite asignar un plano a cada personaje de una sala con máscaras propias. En F7 se recortan las poses habituales y la entrega de objetos. La detección del clic sigue el orden visible de las figuras.

El visor de Windows y WebAssembly detectó los mismos 275 píxeles visibles y descartó los 194 cubiertos del interlocutor. También se comprobaron la superposición del protagonista, la entrega de objetos y el guardado de los planos en Chromium. Windows x64 superó 14 de 14 pruebas. Ambas partidas conservaron los 495 cambios de sala con sus ciclos en las dos plataformas.

Las salas sin máscaras personalizadas conservan el margen de interacción alrededor de los pies.

## 0.62.106 · Máscaras para fondos propios

En las salas de F7 se pueden pintar y borrar dos planos con ratón o pantalla táctil. Cada zona transitable puede mostrar al protagonista delante de ambos o recortarlo con uno de ellos. El editor de Caminos y el motor cambian de plano al entrar en la zona siguiente.

En el recorrido de prueba de (160,106) a (244,106), el personaje reaparece en x=199 en el paso 10. Se verificó el cambio en Chromium y en el visor F7 compilado para Windows y WebAssembly. El bloque con ambas máscaras pasó los 91 casos de compresión. Windows superó 14 de 14 pruebas y las dos partidas mantienen los 495 cambios de sala con sus ciclos en ambas plataformas.

Los actores colocados en la sala siguen en primer plano. El dibujo de máscaras se limita a fondos personalizados.

## 0.62.105 · Fondos personalizados para las salas de F7

El editor permite importar un PNG opaco de las dimensiones de la sala, compartirlo al duplicarla y recuperar el fondo de plantilla. Se conservan los colores RGB de la imagen dentro del bloque comprimido. El editor de actores usa el mismo fondo seleccionado.

Chromium verificó la carga, duplicación, restauración y recuperación ante un archivo ausente. El editor de actores y el visor F7 compilado para Windows y WebAssembly reprodujeron los 46.080 píxeles de la prueba RGB. El bloque personalizado superó los 91 casos de compresión. Windows x64 superó 14 de 14 pruebas y las dos partidas conservaron los 495 cambios de sala con sus ciclos en ambas plataformas.

Las máscaras originales se suspenden al cambiar el fondo. Los personajes y los textos conservan la paleta de la plantilla.

## 0.62.104 · Compresión de gráficos sin pérdida

Se compararon las 1.427 matrices de píxeles de 0.62.103 con sus nuevos desplazamientos tras descomprimirlas. Los 17.091.158 bytes originales coinciden. Al eliminar repeticiones quedan 15.716.042 bytes que se comprimen en 2.345.277. Las demás declaraciones de recursos coinciden con la cabecera anterior. El [lector C++20](engine/core/inflate.hpp) pasó 91 casos de prueba, incluido el bloque completo compilado para Windows.

El ejecutable de Windows pasó de 24.604.672 a 9.388.544 bytes y WebAssembly de 23.942.598 a 6.790.956 bytes. Windows x64 superó 14 de 14 pruebas. En Chromium se comprobaron el saludo, las velocidades de texto y el regreso al mirador. Los 495 cambios de sala con sus ciclos y las 58 entradas del laberinto coinciden entre Windows y web y con la versión anterior. La prueba de máscaras se actualizó tras confirmar también en 0.62.103 que se generan 581 imágenes distintas de objetos y 567 planos.

El tamaño en memoria incluye los gráficos ya descomprimidos. Los archivos editables mantienen sus formatos y su contenido.

## 0.62.103 · Velocidad del texto

El [ensayo de teclado](research/presentacion.md#control-de-velocidad) comprueba las diez posiciones del indicador desde ambas teclas, con y sin una página en curso. El mirador y los diálogos automáticos comparten la preferencia. Las pausas con duración explícita se mantienen y las partidas guardadas de la tienda admiten el tiempo restante de otra velocidad.

Windows x64 superó 14 de 14 pruebas. En Chromium se comprobaron las diez velocidades, los límites del teclado, el saludo completo y el regreso al mirador. La prueba de viaje retoma el camino al acabar la conversación con el pirata. Coinciden los 495 cambios de sala con sus ciclos y las 58 entradas del laberinto en Windows y WebAssembly.

Fuera del saludo inicial aún falta medir los saltos automáticos de línea al calcular la duración. El [desglose del ejecutable](docs/motor.md#tamaño-del-ejecutable-de-windows) documenta la versión 0.62.102.

## 0.62.102 · Ritmo y líneas del mirador

La [presentación](research/presentacion.md) inicia el paseo y la música en el paso 33. Las poses duran 18 pasos cada una. Las 25 páginas del saludo se ajustan según la posición de quien habla. El título del capítulo espera hasta el paso 321 si no se salta.

Windows x64 superó 14 de 14 pruebas. Los 25 contadores y las longitudes de línea coinciden con el ensayo de las rutinas originales. Chromium mostró las 25 páginas, los dos saltos con Esc, la exploración con V y las conversaciones posteriores del vigía. Windows y WebAssembly coinciden en los 495 cambios de sala y las 58 entradas del laberinto. Ambas rutas llegan al muelle 219 pasos antes que en 0.62.101 y conservan los intervalos posteriores.

Queda medir la sincronización con el dispositivo de audio y los tiempos entre intervenciones en una partida original.

## 0.62.101 · Pausas del sheriff y ritmo de los duelos

El [ensayo del reloj](research/reloj_guiones.md) ejecuta el contador y el planificador originales con los guiones de la copia local. La espera se reanuda al pasar por debajo de cero. El sheriff espera 63 pasos antes de hablar, se gira entre frases y se marcha tras el lanzamiento. Los duelos conservan seis golpes sonoros por intercambio, un ciclo de silencio y una pausa final de 20 pasos.

Windows x64 superó 14 de 14 pruebas. En Chromium se comprobaron la pausa inicial del sheriff, el regreso al muelle y el duelo con Carla. Windows y WebAssembly coinciden en los 495 cambios de sala con sus ciclos y las 58 entradas del laberinto. Las dos partidas conservan el orden de salas de 0.62.100 y tardan 802 y 857 pasos más, respectivamente.

Se modela el orden habitual en el que SC 97 ocupa una ranura anterior a SC 98. Queda medir el ritmo de una partida DOS completa y los casos en que se reutiliza una ranura anterior.

## 0.62.100 · Interrupciones en el mirador y en la mansión

El vigía prepara el apellido cuando termina de pedir ayuda. Si el jugador lo corrige, la réplica opcional se decide al terminar «Ah, sí.». El clic y el fin natural de la página activan la misma rama. Escape descarta la intervención pendiente.

Guybrush se aparta de la puerta hasta (100, 105) antes de que el sheriff pronuncie el apellido. Saltar la escena durante la caminata omite esa llamada. Las listas de excusas y de preguntas sobre el secuestro avanzan los registros al abrirse y en los ciclos de espera.

Windows x64 superó 14 de 14 pruebas. En Chromium pasaron el diálogo del vigía y la vuelta al muelle. Las dos partidas completas mantienen el orden de salas de 0.62.99 y tardan nueve pasos más desde el regreso al muelle. Coinciden los 495 cambios de sala con sus ciclos entre Windows y WebAssembly y las 58 entradas de las cuevas. El cotejo de SC 141 confirmó los 768 resultados.

Queda medir en DOS la duración de cada ciclo y el ritmo del paseo. La conversión de seis unidades de reloj a tres pasos del motor sigue siendo una aproximación.

## 0.62.99 · El apellido de Guybrush

El vigía y el sheriff usan la [misma rutina de SC 141](research/vigia.md#el-apellido-de-guybrush). Cada frase reutiliza el apellido entre páginas y marcadores. Las llamadas avanzan el mismo estado que los duelos y el efecto del muelle. También se han incorporado las esperas de las dos listas de respuestas y la réplica opcional del vigía.

El cotejo de SC 141 con los discos originales coincide en 768 de 768 combinaciones y produce 272 apellidos distintos. Windows x64 superó 14 de 14 pruebas. En Chromium se reconoció la frase completa del vigía con Threewink y se comprobó el guardado tras el sheriff y el barrido del muelle. Windows y WebAssembly coinciden en los 495 cambios de sala con sus ciclos y las 58 entradas del laberinto. Las dos rutas conservan la traza de 0.62.98.

El intervalo de espera y el instante exacto en que se prepara cada frase siguen pendientes de contraste con una captura de DOS.

## 0.62.98 · Esgrima y regreso al muelle

La clase, los viajeros de Mêlée, los duelos y el barrido del muelle utilizan los mismos dos registros. El guardado admite el rescate del ídolo antes de la clase. La salida directa al agua conserva ambos valores. Reducir los destellos oculta el barrido sin cambiar las decisiones posteriores.

Windows x64 superó 14 de 14 pruebas. En Chromium se comprobaron el regreso al muelle, la puerta del gimnasio y Carla. Los dos finales, los 495 cambios de sala con sus ciclos y las 58 entradas de las cuevas coinciden entre Windows y WebAssembly. Se mantiene el orden de salas de 0.62.97 y cambia la duración de las partidas. Los dos ensayos aislados del [barrido](research/efecto_muelle.md#estado-compartido-con-la-esgrima) coinciden en la firma de las tablas, los registros finales y la llamada siguiente.

Queda contrastar el orden de llamadas entre escenas durante una partida DOS completa y medir el ritmo de la transición.

## 0.62.97 · Recorridos de las catacumbas

Las partidas nuevas usan los dos registros de ScriptRandom para elegir el grupo, las piezas, la puerta y las indicaciones del navegante. Las partidas que ya guardaban una semilla conservan su secuencia. El editor permite reproducir los cruces con cualquiera de los dos métodos.

Windows x64 superó 14 de 14 pruebas. En Chromium se comprobó la carga dentro de las cuevas. Los dos finales, los 495 cambios de ubicación con sus ciclos y las 58 entradas con sus primeros movimientos coinciden entre Windows y WebAssembly. Se comprobaron 19 cruces y 39 puertas. El editor coincidió con C++ con y sin guía en ambos modos y se contrastaron 226 fotogramas de cámara con el generador nuevo. La comparación aislada con DOS volvió a coincidir en las 128 rondas.

Queda medir cómo se intercalan las llamadas de otras escenas durante una partida DOS completa.

## 0.62.96 · Inicialización y sorteos de las catacumbas

El [ensayo de 16 bits](research/laberinto.md#comprobación-del-banco-de-variables) confirma que el arranque y el reinicio del banco global ponen a cero la variable 263. En una ejecución aislada de EN 39, el guion copia ese valor, descarta el grupo 0 y acepta el 2.

Las 128 rondas aisladas consumieron 878 sorteos. Coincidieron los cinco resultados y los dos registros al final de cada ronda. Windows x64 superó 14 de 14 pruebas. Los 495 cambios de ubicación y las 58 entradas coinciden entre Windows y WebAssembly y conservan la traza de 0.62.95.

La prueba nativa permite inyectar el generador compartido en los mismos selectores de grupo y de pieza que usa el juego. La partida normal mantiene su secuencia local y el formato de guardado. Falta comparar la intercalación de otros guiones durante una partida DOS completa.

## 0.62.95 · Generación de las catacumbas

El motor repite el sorteo si obtiene el grupo anterior, una pieza que debe sustituir o una puerta ausente. El editor también consume los intentos descartados al cambiar de mitad. En la cueva 538 el personaje camina desde la puerta hasta (585, 53). La prueba de entradas comprueba el trayecto y la orientación final.

Windows x64 superó 14 de 14 pruebas. En WebAssembly coinciden los 495 cambios de ubicación y las 58 entradas con Windows. Chromium superó las pruebas del laberinto, su editor y 226 fotogramas de cámara. Las 40 parejas editadas coinciden con C++ en los recorridos y los cruces con guía y sin ella.

Los [sorteos al llegar](research/laberinto.md#sorteos-al-llegar-y-al-cambiar-de-mitad) se contrastan con los bloques físicos. El valor cero del primer grupo anterior es una inferencia. El generador de números sigue siendo local.

## 0.62.94 · Intentos del navegante

El motor y el editor reproducen el [orden de los intentos de LS 206](research/laberinto.md#orden-de-los-intentos). El sorteo consume las repeticiones y los candidatos ausentes. El generador sigue siendo local al laberinto. Las partidas completas leen las cuatro orientaciones del navegante y los rótulos al pasar de una mitad a la otra.

Windows x64 superó 14 de 14 pruebas. En WebAssembly coinciden los 495 cambios y las 58 entradas con Windows. Chromium superó las pruebas del laberinto, su editor y la comparación de 226 fotogramas de cámara.

El verificador contrasta los saltos y las siete marcas con los bloques físicos. El editor y C++ coinciden en 40 combinaciones de piezas editadas, con 6.205 líneas de comparación de navegación y 10.769 líneas en cada prueba de cruce, con guía y sin ella.

## 0.62.93 · Volver por la cueva indicada

El motor y el editor permiten que el navegante señale la [cueva fija 538](research/laberinto.md#selección-de-la-entrada-fija) al entrar por ella. En las combinaciones (4, 14) y (8, 14) se alcanza esa puerta antes de probar el paso inferior. Se comprueba también la restauración de una partida con el destino anterior 906.

La primera indicación cambia en nueve de los 58 casos de prueba. En dos casos se pasa del cruce 906 a la puerta 538 y en siete se pasa de 510 a 538. La prueba de partida completa distingue «Ir a paso» de «Ir a cueva» en pantalla y comprueba la cabeza reflejada al terminar el desplazamiento.

Windows x64 superó 14 de 14 pruebas. En WebAssembly coinciden los 495 cambios de ubicación y las 58 entradas con Windows, con 19 cruces y 39 puertas. Pasaron también `laberinto.py` y `editor_laberinto.py` en Chromium.

El orden exacto del sorteo y la distancia de los actores auxiliares del original siguen pendientes de comparación durante la ejecución.

## 0.62.92 · Entradas de las catacumbas

Se prueban por separado las 58 entradas de las 24 combinaciones iniciales con cueva móvil. En cada caso se pulsa la entrada desde el vestíbulo, se sigue la primera indicación y se guarda y carga la partida resultante. El [informe](docs/motor.md#entradas-del-laberinto) separa estos casos de las dos partidas completas.

Windows x64 superó 14 de 14 pruebas. En WebAssembly y Windows coinciden los 495 cambios de las partidas completas y los resultados de las pruebas de cuevas, con 21 cruces y 37 puertas.

La [comprobación de los bloques originales](research/laberinto.md#selección-de-la-entrada-fija) revela una diferencia pendiente en el tratamiento de la cueva 538. El recuento cubre las entradas y su primer movimiento, sin garantizar todos los sorteos ni la equivalencia funcional con DOS.

## 0.62.91 · Desvíos y conexiones del bosque

La partida con Herman visita al sheriff en el callejón, entra en la iglesia antes de la boda, recorre los dos lados del barranco y recoge la nota de la playa oeste. La otra partida conserva el recorrido corto. Durante la clase de esgrima se compara una franja de 320 × 32 píxeles con el fondo del gimnasio en ambas partidas.

Windows x64 superó 14 de 14 pruebas. En Chromium se completaron ambos finales en WebAssembly. Los 273 cambios al volver con Herman y los 222 al volver con la tripulación coinciden en orden y ciclo con Windows.

La [medición](docs/motor.md#cobertura-de-los-dos-recorridos) pasa de 79 a 86 de 87 ubicaciones lógicas (98,85 %). Se conservan los 143 pares dirigidos anteriores y se añaden 33. Las conexiones observadas del bosque pasan de 21 a 47 de las 47 declaradas. El estado 60 queda fuera porque se usa para la vista previa. La clase normal muestra ese fondo desde la ubicación 43. No se ha medido la equivalencia funcional global.

## 0.62.90 · Cobertura de las partidas completas

Los [dos recorridos](docs/motor.md#cobertura-de-los-dos-recorridos) visitan 79 de 87 ubicaciones lógicas (90,80 %). Hay 229 cambios al regresar con Herman y 222 al regresar con la tripulación. En conjunto se observan 143 pares dirigidos distintos.

Windows x64 superó 14 de 14 pruebas. En Chromium se completaron ambos finales en WebAssembly. `tests/cobertura_recorrido.py` comprobó que los 451 cambios coinciden en orden y ciclo con Windows.

Quedan fuera el callejón (32), la vista previa del gimnasio (60), la playa oeste (130), la iglesia antes de la boda (178) y los cruces 208, 210, 214 y 219 del bosque. Esta medida incluye estados de depuración y distingue ubicaciones que comparten escenario. La equivalencia funcional global sigue sin medirse.

## 0.62.89 · Regreso al muelle por bloques

Al salir del primer plano, el muelle aparece en bloques de 8 × 4. La caída al agua y el modo de destellos reducidos conservan el cambio directo. El [análisis de la transición](research/efecto_muelle.md) documenta el orden de selección, la comprobación binaria y las diferencias de ritmo y de estado aleatorio.

Windows x64 superó 14 de 14 pruebas. En Chromium pasó `muelle.py`. Tras un fallo intermitente con la espera fija, `transeunte_muelle.py` comprobó la imagen de la puerta cerrada en tres ejecuciones consecutivas.

Hay 1.648 de 1.649 bloques con alguna revisión y 1.140 de 1.152 bloques con instrucciones vinculados parcialmente al código. Otros 11 gestionan recursos. Queda [SC 13](research/sc13.md) sin vincular. La equivalencia funcional global sigue sin medirse.

## 0.62.88 · Entregas en conversaciones creadas en el editor

El [campo Entregar objeto](editor/README.md#entregar-un-objeto-a-un-personaje) permite asociar una pregunta con un objeto disponible. En F7, los personajes se orientan, realizan el gesto de SC 10 y cambian la propiedad del objeto antes de la respuesta. El inspector muestra al receptor y permite pausar la secuencia.

Windows x64 superó 14 de 14 pruebas y la prueba adicional de salas creadas. En Chromium pasaron `editor_entrega.py`, `editor_actores.py`, `editor_crear.py`, `visor_salas.py` e `inspector.py`. La demo de dos salas se compiló aparte con la cabecera generada por `editor_crear.py --cxx`.

La entrega genérica se usa en las salas creadas en el editor. Falta confirmar una llamada en la aventura original y medir sus tiempos. Se conservan las secuencias propias de Herman, el mono y los hermanos del circo.

## 0.62.87 · Transeúnte del muelle

Desde **F8 → Mêlée → 2**, pulsa **F8 → I → 7 → F8**. El transeúnte recorre el camino entre el bar y la calle en uno de los dos sentidos. Abre y cierra la puerta solo si la encuentra cerrada. La prueba devuelve la cámara al encuadre anterior.

Windows x64 superó 14 de 14 pruebas, incluidos ambos sentidos con puerta abierta o cerrada. Chromium verificó el paseo, la puerta, el encuadre y el regreso con F9 mediante `tests/transeunte_muelle.py`.

El inicio es manual. Los guiones examinados activan el tránsito automático en las calles 34 y 35 y solo precargan recursos en el muelle.

## 0.62.86 · Retirada de la capa 897 en el retrato de Esteban

La historia de LeChuck ejecuta las dos retiradas de la imagen 897 tras los mensajes de la cena y el barco fantasma. La prueba contrasta el PNG con el disco y comprueba qué sucede al avanzar, esperar u omitir el relato.

Windows x64 superó 14 de 14 pruebas. En Chromium, `tests/retratos.py` comprobó las expresiones de Mancomb y Esteban, el encendido y apagado de 897 desde F8, su retirada tras la cena y el regreso al diálogo anterior con F9.

La capa parte apagada. Solo se ha confirmado su retirada. Se puede encender con F8 durante la conversación de prueba.

## 0.62.85 · Prueba del cierre de la boca en la explanada

En **F8 → Llave → 5**, pulsa **F8 → I → 7 → F8** para probar el cierre y la reapertura. El motor conserva el acceso al pasadizo. El verificador de la oreja compara los siete gráficos y sus máscaras con los bloques originales del disco 6.

Windows x64 superó 14 de 14 pruebas. En Chromium, `tests/llave.py` identificó los doce fotogramas en orden, comprobó la entrada al pasadizo y verificó que F9 recupera la partida original.

La asociación de LS 201 con C++ corresponde únicamente a esta prueba. Sigue sin confirmarse una llamada durante la partida normal.

## 0.62.84 · Usar la cacerola con los doblones

En Mêlée, al pulsar Usar se pueden seleccionar los doblones como primer objeto. Cuando dos objetos se reenvían la orden sin condiciones, se muestra la respuesta de SC 3 y se vuelve a caminar. La pala sigue seleccionada al cambiar de página con Q o A y elegir el segundo objeto con las teclas 1 a 6. Se conserva el atajo de dar dinero al trol al seleccionar los doblones sin elegir Usar.

Windows x64 superó 14 de 14 pruebas. En Chromium pasaron `recogida_melee.py`, `lista_melee.py` y `puente.py`.

La [comprobación de SC 2](research/sc13.md) cubre los reenvíos mutuos dentro de una orden. El reinicio periódico de SC 13 sigue pendiente de confirmar.

## 0.62.83 · Precarga condicional del traje de lectura

La auditoría reconoce la [entrada de la sala 44](research/lector44.md) y valida los dos saltos a la terminación. El verificador de la carta prueba las cuatro combinaciones de condiciones y rechaza 16 alteraciones individuales del bloque. El motor ya incorpora el traje al compilar. No se ha cambiado el comportamiento de la partida.

El inventario registra 1.643 de 1.649 bloques con revisión catalogada. De los 1.152 bloques con instrucciones, 1.135 mantienen una asociación parcial con el código, 11 gestionan recursos y 6 quedan pendientes. Entre ellos, [SC 13](research/sc13.md) sigue sin una llamada de inicio confirmada.

## 0.62.82 · Inspector de variables en F8

El botón Variables y la tecla V abren 15 páginas de consulta en la partida normal y en las escenas de prueba. Las coordenadas aparecen en la primera página. La lista de ingredientes distingue lo que ya se ha echado en la olla de lo que se lleva en el inventario.

Windows x64 superó 14 de 14 pruebas. La prueba de depuración recorre las 15 páginas en los 84 destinos y compara la partida antes y después. En Chromium pasaron `inspector.py`, `iluminacion.py` y `luces_stan.py`.

El inspector muestra una selección de valores y no permite editarlos.

## 0.62.81 · Textos del inicio histórico y el prólogo

El editor permite cambiar las 17 cartelas del prólogo y las cinco entradas de texto de la sala 90. Guarda las variantes sin cambiar las marcas musicales, las fuentes ni los tiempos. La selección de espacios es una muestra y las siete cadenas originales permanecen intactas.

Windows x64 superó 14 de 14 pruebas. En Chromium pasaron `editor_inicio.py`, `editor.py`, `editor_respuestas.py`, `sala90.py` y `prologo.py`. El ZIP de fuentes generó en una carpeta temporal un `recursos.hpp` idéntico al de la compilación web.

La vista previa de estas dos pantallas es estática y usa los colores VGA.

## 0.62.80 · Edición de respuestas y diálogos de Herman

El editor incorpora 29 entradas de respuestas que antes estaban en C++, incluidas las descripciones compartidas con el circo, los doblones y el graznido del loro. También muestra las 108 entradas de Herman y protege las 11 que borran texto en pantalla.

Windows x64 superó 14 de 14 pruebas. En Chromium pasaron `editor.py`, `editor_respuestas.py`, `editor_herman.py`, `piratas.py`, `herman.py`, `comensales.py` y `estofado.py`. Una copia temporal del juego generó dos páginas modificadas de `barSleep` en `recursos.hpp`.

El índice de objetos encuentra coincidencias de texto en 200 de 253 respuestas literales. Esta medida solo cubre respuestas directas y no acredita la equivalencia del juego.

## 0.62.79 · Paletas de personajes del modo 4

Se aplican las sustituciones de los ocho trajes identificados en 15 guiones. Stan y Meathook usan sus paletas locales en las escenas correspondientes. La escultura, la ola, el cañón, el personaje del mapa, los ruidos del despacho y el impacto final mantienen sus tablas separadas del fondo.

Windows x64 superó 14 de 14 pruebas. En Chromium pasaron `terraza.py`, `luces_stan.py` y `despacho.py`. Se comprobaron los siete ángulos de la escultura en ambos modos y la recuperación de los colores de Stan al volver a VGA.

El contraste con capturas DOS en todas las escenas queda pendiente.

## 0.62.78 · Luz de sala y variantes de vídeo

SC 5 restablece la iluminación a 11 al entrar. F8 permite ensayar la oscuridad con L y probar la respuesta de Mirar del cartel del muelle. El modo 4 global cambia las tintas de la sala 90, omite las nubes y su espera en la presentación y activa el diálogo de la primera visita a la grieta.

Windows x64 superó 14 de 14 pruebas. En Chromium pasaron `iluminacion.py`, `sala90.py` y `prologo.py`. Se contrastaron la frase de la grieta píxel a píxel, la entrada táctil y la vuelta a la partida.

La oscuridad es una opción de prueba. Los guiones de la copia encienden la luz.

## 0.62.77 · Regreso de Carla y versión VGA

Tras el duelo, Carla camina hasta la puerta 722. Al llegar suena la apertura. Quince pasos después se cierra la puerta y suena el cierre. Tras otros treinta pasos se recupera el control. La despedida y la visita sin espada comparten la salida. Ctrl+V muestra la cadena 28 de SC 1 en tinta 9, como indica SC 20.

Windows x64 superó 14 de 14 pruebas. En Chromium pasaron `version_vga.py`, `carla.py` y `carta_carla.py`. Se comprobó el color del texto y la restauración del fondo al terminar el aviso.

La revisión abarca 1641 de 1649 listados. Hay 1134 asociaciones parciales con C++, 497 bloques de datos o terminaciones y 10 bloques de gestión de recursos cotejados con los discos. Quedan ocho pendientes. No se ha medido la equivalencia completa.

## 0.62.76 · Editor de colores

Desde Salas se pueden editar las sustituciones del modo 4, comparar el fondo con VGA y guardar los cambios con control de revisiones. El catálogo incluye 81 fondos y la variante 0215.

Windows x64 superó 14 de 14 pruebas. Se verificaron los 82 fondos de la API y en Chromium se comprobaron cambios, recarga y herencia en escritorio y móvil.

La vista previa se limita al fondo fijo.

## 0.62.75 · Colores de sala en modo 4

F8 permite alternar entre VGA y las sustituciones de color del modo 4 con C o pulsando el botón superior izquierdo. La opción sigue activa al cambiar de escena y se reinicia al cerrar el programa. Las 189 órdenes de entrada de 68 salas están en `game/colores_modo4.json`. El claro 215 añade su propio cambio a los de la sala 58.

Windows x64 superó 14 de 14 pruebas. En Chromium pasaron `sala90.py`, `publicidad.py` y `carta_carla.py`. El inicio histórico se comprobó con las dos paletas, incluidos el teclado, el botón táctil y la conservación del guardado.

El remapeo afecta a fondos y objetos dibujados sobre ellos. No reproduce el adaptador gráfico completo. En las salas 9, 43, 60 y 69 los índices afectados no aparecen en los gráficos analizados, por lo que la prueba compara también una rampa de índices.

## 0.62.74 · El saludo de Carla

El retrato de la sala 62 espera 15 pasos antes de la primera frase. Los ojos cambian con la segunda y permanecen visibles cinco pasos después del texto. Esc permite saltar el saludo. La cámara, la paleta y las máscaras anteriores se recuperan al terminar el dibujo. La prueba de F8 aplica los cuatro cambios de color de EN 62 a la imagen.

Windows x64 superó 14 de 14 pruebas. En Chromium pasaron `carla.py` y `carta_carla.py`. Se comprobó el retrato antes de hablar, la superposición de los ojos y la posición de las dos frases en VGA y en la prueba de modo 4. El indicador F8 se desplaza abajo durante el saludo.

La asociación de EN 62 es parcial. El modo 4 se limita al remapeo del retrato y falta comparar la presentación con DOS.

## 0.62.73 · La carta de Carla

La entrega de la carta y el diálogo sobre el secuestro comparten la lectura, el acercamiento de Carla, la pausa antes de reaccionar y el gesto de guardar la carta. Solo la entrega directa incluye «¿Qué es esto?». En esa ruta Carla se une al final de la salida. En la otra ya se ha unido al elegir la respuesta. La puerta 722 reproduce los efectos 2 y 3 al abrir y cerrar.

Windows x64 superó 14 de 14 pruebas, incluidas las dos rutas de reclutamiento. En Chromium pasaron `carta_carla.py`, `carla.py` y `vigia.py`. La entrega directa comprueba el dibujo de la carta, las siete páginas y la apertura y el cierre de la puerta.

La sala 44 usa el traje 68 desde los recursos compilados. Las órdenes de reserva y liberación de memoria del original siguen sin asociación. Falta comparar la velocidad de los pasos y el encuadre con DOS.

## 0.62.72 · Retratos de la taberna

Mancomb, Esteban y el vendedor esperan nueve pasos antes de hablar. Los parpadeos cambian de imagen cada tres pasos. El rótulo de la oferta espera seis pasos después de iniciar LS 202 y alterna cada quince pasos. La rama de Esc conserva la fase del rótulo cuando ya ha empezado.

Windows x64 superó 14 de 14 pruebas. La prueba de la taberna recorrió 402 estados de menú y 67 opciones. En Chromium pasaron `publicidad.py`, `retratos.py` y `taberna.py`, con comprobaciones del rótulo, el modo 4 y la restauración de la partida al salir de F8.

La prueba opcional del vendedor aplica los cinco cambios de color de EN 82. LS 201 alterna los objetos 857 y 854 cada seis pasos. Ambos contienen los mismos píxeles negros. No se ha identificado una llamada en SC 90 y la prueba queda limitada a F8.

## 0.62.71 · Controles durante la travesía

Al terminar la receta se cancela la acción pendiente. El panel desaparece durante la nube y vuelve mientras Guybrush duerme. El clic de despertar conserva la orden y deja transcurrir 36 pasos de animación y 10 con el traje habitual antes de la frase. El fuego y la olla cambian de imagen cada tres pasos. Cada ronquido termina antes de sortear la siguiente pausa.

Windows x64 superó 14 de 14 pruebas, incluidos 24 ciclos de sueño. En Chromium pasaron `travesia.py` y `viaje.py`, con comprobaciones del panel durante la nube, el sueño y el despertar, del audio del título y de la llegada a cubierta.

SC 18 y SC 19 tienen una asociación parcial para el viaje, el despertar y el avistamiento. Quedan 28 bloques sin asociar. Falta comparar la duración de estas escenas con DOS y revisar otros usos de los controles.

## 0.62.70 · Entradas laterales del bosque

Al pasar de una sala a otra por `Coast::arrive`, el motor recuerda la sala de origen y cancela la acción pendiente, incluido el uso de la pala. En las entradas del bosque guarda el objeto de destino. Las entradas 669 y 668 dirigen al personaje hacia (27, 120) y (294, 120) respectivamente, ajustando la posición a la zona transitable.

Windows x64 superó 14 de 14 pruebas. En Chromium pasaron `bosque.py`, `puerta_gimnasio.py` y `carla.py`. Se comprobaron seis posiciones de llegada y se actualizó la prueba de Carla para validar la camiseta en el orden de inventario y la recarga completa.

La asociación de SC 6 y SC 7 es parcial. Quedan fuera las secuencias que cambian de escena sin pasar por `arrive` y la comparación de tiempos con DOS.

## 0.62.69 · La puerta del gimnasio

La llamada al instructor respeta los cinco golpes de SC 57 y LS 200. La puerta interior se puede abrir, cerrar y atravesar en F8. El guardado de prueba conserva su estado en `@GYMDOOR`. En la partida normal la entrada sigue formando parte de la lección.

Windows x64 superó 14 de 14 pruebas. En Chromium pasó `puerta_gimnasio.py`, incluidas las dos llamadas al instructor y la apertura, el cierre, la recarga y la salida desde F8.

Quedan 32 bloques sin asociar. La prueba de F8 aporta una asociación parcial para OC 713. Falta comparar la cadencia con DOS.

## 0.62.68 · Antorchas y cerraduras de la cárcel

La cárcel guarda las imágenes de las tres antorchas, sus sorteos y la fase del reloj en `@TORCHES`. Cada tres pasos se elige una imagen diferente para cada antorcha. Las dos ramas del vertido de grog inician el efecto 47 en el paso 15 y lo detienen en el 60. El registro de sonidos incorpora ocho vínculos que faltaban.

Windows x64 superó 14 de 14 pruebas. Se cotejaron 150 pasos de las tres antorchas y se verificó la orden de sonido de ambas celdas. En Chromium pasaron `repelente.py` y `grog.py`, incluidas las dos despedidas de Otis y la liberación de la rata.

El guion de salida de la cárcel libera recursos que el motor mantiene compilados. Sigue pendiente de asociación y el total se mantiene en 33 bloques. La cadencia programada queda por comparar con una ejecución DOS.

## 0.62.67 · Puertas interiores de las tiendas

Las dos tiendas comparten la secuencia de apertura y cierre de los objetos 381 y 401. Al abrir, Guybrush se gira, extiende el brazo y abre en el paso 9. Recupera el control en el 12. Al cerrar, el cambio ocurre en el paso 6. El sonido coincide con el cambio de la puerta. La fachada conserva su acción directa.

Windows x64 superó 14 de 14 pruebas tras corregir la espera del recorrido completo para respetar los gestos de puerta. Pasaron en Chromium `usar_puerta.py`, `puerta_vudu.py`, `sugerencias.py` y `salida_tienda.py`.

La prueba de navegación compara el recorrido del tendero tras el mostrador con el límite de paso de Guybrush en la sala 30.

## 0.62.66 · El recoge-plátanos y la fuga de la choza

Al intentar escapar con el recoge-plátanos, Guybrush vuelve al soporte, deja la herramienta y regresa al agujero. Esc omite la ida y conserva la devolución. Antes de pasar por el agujero se muestra la pose 11 durante seis pasos. Después del trato con los habitantes, la respuesta sobre el cuenco de huesos cambia y el agujero remite a la puerta incluso cuando está cerrada.

Windows x64 superó 14 de 14 pruebas. Se verificaron la vuelta al agujero, la omisión con Esc, las fugas posteriores y las respuestas con la puerta abierta y cerrada. La prueba táctil `aldea.py` en Chromium comprobó la retirada y la reposición de la herramienta en pantalla antes de la fuga.

Al salir de la aldea se reinician los gestos del grupo y la selección de órdenes. Hay 34 bloques sin asociación. EX 27 sigue entre ellos porque libera dos recursos que el motor mantiene compilados.

## 0.62.65 · Banderines del claro del circo

Los dos banderines recorren sus tres imágenes de ida y vuelta. Comparten un generador local y sortean la espera tres pasos después de cada dibujo. El registro opcional `@FLAGS` guarda las dos fases, las esperas y los dos registros aleatorios. Al volver al claro o cargar una partida antigua empiezan desde el primer fotograma.

Windows x64 superó 14 de 14 pruebas. La prueba de isla coteja los píxeles de los dos banderines durante 150 pasos con cuatro recargas y verifica la reentrada. En Chromium pasó `circo.py`, incluido el cobro, la recarga y la compra del mapa.

Las dos respuestas de la carpa están en el JSON del circo y se cotejan con el disco 5. La velocidad rápida solo se aplica dentro del claro en zonas superiores a 7. El recuento deja 35 bloques sin revisar.

## 0.62.64 · Umbral de la cocina

La puerta 323 del bar abre la zona de paso 10 durante el recorrido de LS 218. Guybrush atraviesa el umbral y la música del bar se detiene al cambiar de sala. Al volver, la zona sigue cerrada al movimiento libre. Las órdenes y el guardado se bloquean durante el cruce.

Pasaron 14 de 14 pruebas en Windows x64, incluidas las entradas con el cocinero tras la cortina y después de superar las tres pruebas. En Chromium pasaron `umbral.py`, `comensales.py` y `audio_cocina.py`. La primera registra el desplazamiento visible hasta la pared y comprueba la vuelta al bar.

El destino indicado por el guion es (660,120). La proyección del motor sobre el mapa da (638,116). Quedan 36 bloques sin revisar.

## 0.62.63 · Primera visita a la grieta

El menú F8 permite activar en la jungla la variante de la sala 18 para modo 4. Al entrar se marca la visita y la pregunta se muestra al paso siguiente. La salida limpia la selección de cuerda, el destino y la orden de la sala. GAP conserva dos bits opcionales al final del registro. Las partidas anteriores se leen con ambos desactivados.

Pasaron 14 de 14 pruebas en Windows x64. En Chromium pasaron `atlas.py` y `recogida_isla.py`. Esta última comprueba los píxeles de la pregunta tras recuperar la partida temporal de F8.

El contraste con los discos cubre la frase, las zonas transitables y los guiones de entrada, salida y cambio de nivel. Quedan 37 bloques sin revisar. El fondo VGA carece del índice 8 al que se aplica la sustitución local de color. La duración de la espera en DOS sigue pendiente de comparación.

## 0.62.62 · Los caniches de la mansión

Cada uno de los cinco grupos de animación conserva su espera y su fotograma al guardar y cargar. Los ladridos cambian de posición y color quince veces. La carne sale del inventario al lanzarla. Si no está condimentada, se reanudan las cinco animaciones. Si lleva el pétalo, los perros se duermen y se abre el paso antes del aviso.

Windows x64 superó 14 de 14 pruebas. En Chromium pasaron `mansion.py`, `gobernadora.py`, `lista_melee.py` y `despacho.py` con y sin omitir la escena. La prueba nativa compara los píxeles de los perros durante 120 pasos con recargas repetidas.

Al salir del jardín se descartan los relojes de los perros. El decorado en primer plano del vestíbulo se limita a esa sala. Las salidas de las salas 36 y 53 tienen asociación parcial y quedan 38 bloques por revisar.

## 0.62.61 · Avisos del puente y repelente de ardillas

El duende espera de cuatro a siete segundos entre avisos. Si está conversando, omite el aviso y programa el siguiente. Guardar y cargar conserva la espera y el tiempo restante del texto visible. Usar el repelente con el duende provoca su respuesta específica sin contar como oferta de pago. Darle el repelente sí cuenta como intento.

Windows x64 superó 14 de 14 pruebas. En Chromium pasaron `puente.py`, `camino.py` y `lista_melee.py`. La prueba del puente verifica la aparición y retirada del aviso por píxeles. La prueba nativa contrasta las dos órdenes con el repelente y la reanudación del temporizador.

Las pruebas amplían la comprobación de LS 202, LS 203 y OC 637, que ya figuraban como parciales. El recuento de revisión no cambia.

## 0.62.60 · El pago del puente

Al entregar el pescado, el duende extiende la mano y Guybrush responde al gesto. Después de cruzar, Guybrush se vuelve a mirar al duende y retoma el camino. Los siete gestos de la reacción conservan sus duraciones individuales y las capas que cada acción hereda de la anterior. Al salir se limpian el gesto, el diálogo y el control del peaje.

Windows x64 superó 14 de 14 pruebas. En Chromium pasaron `puente.py`, `camino.py` y `mapa.py`. Se comprobó la retirada del pescado, la vuelta al mapa en (171,135), la clase de esgrima y la migración de ISLA 8. `research/puente.py --check` verificó los bloques de los discos y los 158 grupos de texto del puente y del gimnasio.

La salida de la sala 57 tiene asociación parcial. Quedan 40 bloques sin revisar. Las duraciones se han obtenido del guion, a falta de una comparación visual y temporal en DOS.

## 0.62.59 · Regreso al mapa de Mêlée y seguimiento del tendero

Los encuentros del camino interrumpen la música del mapa y retiran a los viajeros. Al volver, el nombre de Guybrush aparece de nuevo durante dos segundos. El guardado recuerda el tiempo restante. En el bosque, cuando el tendero llega de espaldas a una salida, se ven los cuatro fotogramas de su despedida antes del siguiente tramo. La secuencia del cartel conserva su propia lógica.

Windows x64 superó 14 de 14 pruebas. En Chromium pasaron `camino.py`, `mapa.py`, `tendero.py` y `bosque.py`. La prueba del camino comprueba los píxeles del nombre tras el préstamo y el duelo. `research/seguimiento.py` y `research/viajeros.py` contrastan las instrucciones con los listados.

Se incorporan las salidas de las salas de archivo 58 y 85 como asociaciones parciales. Quedan 41 bloques sin revisar.

## 0.62.58 · Lectura de documentos y primer plano de Meathook

El mapa y la receta interrumpen la escena hasta que se pulsa un botón del ratón o Escape. La tecla Q no cierra el documento ni desplaza el inventario oculto. El dibujo a pantalla completa conserva la cámara, la paleta y las máscaras de la escena anterior. El primer plano de Meathook usa las seis imágenes y las esperas de LS 200 de la sala 50.

Windows x64 superó 14 de 14 pruebas. En Chromium pasaron `camisetas.py`, `lista_barco.py` y `meathook.py`. La última prueba retira el temporizador exclusivo de la tienda vudú al preparar la partida del cruce. `research/meathook.py` contrasta las tres salidas y la secuencia de esperas con los listados.

Las salidas de las salas 50, 63 y 84 tienen asociación parcial. Quedan 43 bloques por revisar. Sigue pendiente medir los tiempos frente a la ejecución original.

## 0.62.57 · Paleta del cruce del cable

En la sala 48 se puede probar con F8, I y 7 la rama de vídeo 14 de LS 200. Cambia el resaltado de la lista y alterna dos entradas de paleta. Al salir se recuperan los colores normales. El fondo VGA y la puerta no usan esas entradas, por lo que la prueba de píxeles incluye una muestra que sí las usa.

Windows x64 superó 14 de 14 pruebas. En Chromium pasaron `postes.py`, `lista_melee.py` y `luces_stan.py`. La prueba del cruce comprueba el resaltado 13 → 12 → 13 y recorre los postes hasta la casa tras recargar.

El registro incorpora LS 200 y EX de la sala 48 como asociaciones parciales. Hay 1.603 de 1.649 bloques con alguna revisión y 1.106 de 1.152 bloques de lógica con asociación parcial. Quedan 46 sin revisar.

## 0.62.56 · Orden de recogida en Mêlée

La lista muestra las nuevas adquisiciones en orden y se desplaza hasta la última. La carne conserva su puesto mientras está en la olla. Al embarcar, los folletos se añaden después de los objetos de Mêlée que viajan. El orden se conserva al desembarcar y al guardar.

Windows x64 superó 14 de 14 pruebas. En Chromium pasaron `lista_melee.py`, `recogida_melee.py`, `orden_barco.py` y `equipaje.py`. El control de `research/inventario_seis.py` verificó en los discos los tramos de la cocina, la mansión, Stan y el muelle.

Las partidas antiguas siguen funcionando. No se puede reconstruir el orden de las recogidas que se hicieron antes de registrar su historial.

## 0.62.55 · Inventario de seis filas en Mêlée

La vista **Lista** reúne los objetos de las páginas de Mêlée. Las flechas, Q y A desplazan una fila sin cancelar el primer objeto de una combinación. Las teclas 1 a 6 activan los objetos visibles con el verbo seleccionado. Al guardar se conserva el desplazamiento. Al embarcar se mantiene la vista y se ajusta la posición al inventario disponible.

Windows x64 superó 14 de 14 pruebas, incluida la combinación de carne y pétalo en ambos órdenes. En Chromium pasaron `lista_melee.py`, `tienda.py`, `orden.py` y `lista_barco.py`. La prueba de la cárcel comprueba once objetos y la carga en una posición intermedia.

La lista parte del orden de las páginas. El circo, el mapa y la prueba del loro mantienen sus controles específicos. Queda trasladar la cronología de las recogidas de Mêlée al barco.

## 0.62.54 · Equipaje al desembarcar y mentas para Herman

El vuelo conserva la vista de lista y la posición se ajusta al tamaño de la bolsa. Los objetos que llegan a la isla mantienen su orden relativo. La tinta y las mentas siguen disponibles tras cocinar. La camiseta del tesoro aparece si no se quemó ni se echó al caldero. En la aldea, Herman acepta las mentas y sigue dispuesto a intercambiar el recogeplátanos.

Windows x64 superó 14 de 14 pruebas, incluidos los dos recorridos completos y el intercambio con Herman tras guardar y cargar. En Chromium pasaron `equipaje.py`, `lista_isla.py`, `recogida_isla.py` y `camisetas.py`. El [contraste con los discos](research/inventario_seis.md) incluye los objetos que se pierden durante el vuelo y las dos frases sobre las mentas.

Las partidas antiguas sin registro del desembarco conservan la distribución de la isla. El examen de la tinta utiliza la respuesta general. Las reacciones de otros objetos a la tinta quedan pendientes.

## 0.62.53 · Orden de recogida en la isla

La lista registra las altas y bajas de objetos durante la exploración, incluso si se juega por páginas. La llave y los memos recuperan sus puestos reservados. Los objetos que cambian de nombre conservan su posición. El [formato de guardado](research/inventario_seis.md) conserva el historial sin exigirlo en partidas anteriores.

Windows x64 superó 14 de 14 pruebas. Se verificaron la recogida de la bala antes de la pólvora, el uso de la pólvora en la presa, la carga de partidas anteriores y el rechazo de historiales truncados. En Chromium pasaron `recogida_isla.py`, `lista_isla.py`, `platanos.py` y `orden_isla.py`.

El equipo recibido al llegar a la isla y las partidas sin historial usan como base el orden de las páginas. Queda trasladar la cronología del equipo desde el barco.

## 0.62.52 · Inventario de seis filas en la isla

La vista **Lista** separa los cinco plátanos, conserva las dos cuerdas y permite usar objetos de páginas distintas. Comparte las flechas y los atajos del barco. En las cuevas cambia el color de los objetos y las flechas. El guardado recuerda la posición de la lista.

Windows x64 superó 14 de 14 pruebas, incluida la resolución de la presa con la piedra y la brújula en filas separadas. En Chromium pasaron `lista_isla.py`, `platanos.py` y `lista_barco.py`.

Los objetos de la isla aparecen en el orden de las páginas, sin reconstruir todavía la cronología de las recogidas. El mapa y la boda mantienen sus controles propios.

## 0.62.51 · Orden de recogida y guardado del inventario del barco

Las nuevas recogidas del barco aparecen al final de la [lista](research/inventario_seis.md). Al abrir la caja, el premio aparece junto al cereal aunque se haya recogido otro objeto después. Las partidas conservan la vista y el desplazamiento de la lista mediante una extensión opcional del formato ISLA 23.

Windows x64 superó 14 de 14 pruebas. En Chromium pasaron `orden_barco.py`, `premio_barco.py` y `lista_barco.py`. Se comprobó la carga con y sin historial, la recuperación del desplazamiento y el rechazo de identificadores inválidos, repetidos o truncados.

El equipo anterior al embarque y los objetos que ya estaban presentes en guardados sin historial conservan el orden de las páginas. La partida antigua no contiene datos para deducir la cronología de esas recogidas.

## 0.62.50 · Lista de seis objetos en el barco

La [lista del inventario](research/inventario_seis.md) muestra hasta seis filas, con flechas y atajos Q y A. Se puede seleccionar por número o pulsar el objeto. Desplazar la lista conserva la orden en curso, incluso cuando el objeto seleccionado sale de la vista. La vista por páginas sigue disponible.

Windows x64 superó 14 de 14 pruebas. En Chromium pasaron `lista_barco.py`, `travesia.py` y `fuego_cocina.py`. Se han revisado total o parcialmente 1.601 de 1.649 bloques. Quedan 48 sin revisar.

La lista emplea el orden de las páginas del barco. Los guiones originales consultan la posición de cada objeto en el inventario del actor. Falta reproducir el orden de adquisición y el salto al final tras recoger un objeto.

## 0.62.49 · Recuperación de la espada y regreso al muelle

La [salida del agua](research/salida_agua.md) proyecta los tres destinos sobre el fondo a altura 128. Tras coger el ídolo, Guybrush solo se detiene ante la espada si se la quitaron. La espada desaparece quince pasos después de la última frase y la marcha se reanuda otros quince pasos más tarde. La escalada usa ocho cuadros del traje 35. El traje 66 muestra cómo asoma por el muelle antes del reencuentro o del secuestro.

Windows x64 superó 14 de 14 pruebas. En Chromium pasaron `salida_agua.py`, `muelle.py` y `fauna.py`. La revisión alcanza 1.600 de 1.649 bloques, con 1.103 asociaciones parciales de lógica y 49 pendientes.

Los tiempos proceden de los guiones y del reloj nominal. Quedan por contrastar con una captura de la ejecución original.

## 0.62.48 · Inventario de la cocina y objetos del viaje

La camiseta del tesoro ocupa la tercera fila de la sexta página del barco. El [mapa, las dos camisetas y las mentas](research/inventario_cocina.md) piden un complemento al usarlos en la cocina. Fuera de ella se puede consultar el mapa, probar las mentas y leer las respuestas de Guybrush sobre cada camiseta.

El caldero permite desechar las camisetas, la tarjeta de Stan y el pétalo sin completar ingredientes. El guardado distingue esos objetos de los quemados. Guybrush solo comenta que el mapa contiene pasos de baile al quemarlo si antes se negó a echarlo al guiso. La partida conserva esa decisión.

## 0.62.47 · Mecha, carga y disparo del cañón

Colocar la mecha ocupa tres pasos y cargar la pólvora ocupa nueve. Al abandonar la cubierta se interrumpe el encendido sin gastar la pólvora. Al volver, la mecha se muestra instalada y apagada. Queda por comprobar su pose al regresar en DOS.

La [cuenta atrás](research/canon-barco.md) dura 132 pasos a 30 Hz y continúa durante la entrada de Guybrush en el cañón. El disparo en vacío muestra humo durante 21 pasos. Con pasajero, el traje 80 cambia de acción en el paso 25 y dispara el sonido 29 en el 103. En el paso 118 comienza el vuelo.

## 0.62.46 · Puerta y música de la tienda de vudú

Al entrar desde la calle, [la puerta](research/puerta_vudu.md) permanece abierta durante el paseo inicial. Cuando Guybrush llega, se oye el cierre y comienza la espera de 30 pasos para la música. Las órdenes posteriores de movimiento ya no retrasan el tema. Abrir la puerta desde dentro dura 12 pasos y cerrarla dura 6. Al salir se detiene la música y la puerta exterior se cierra tras 30 pasos.

Las etiquetas opcionales `@VOODOO` y `@VUDUEXIT` conservan las esperas pendientes al guardar en la tienda o en la calle. Las partidas anteriores siguen siendo legibles.

## 0.62.45 · Entrada y sonidos de la bodega

Las tres parejas animadas de la [bodega](research/bodega.md) duran tres pasos cada una. LS 200 elige entre los efectos 65, 63 y 64 con el generador del motor y un estado independiente. El guion de entrada espera tres pasos antes de mostrar las cuatro páginas de Guybrush si la marca 321 está activa. La marca se puede activar en F8 para observar esa rama sin modificar el guardado.

## 0.62.44 · Luces del astillero en modo debug

La [rutina local 202](research/astillero_luces.md) de la sala 59 está disponible en la sesión de Stan con I y 7. El cambio entre puerta abierta y cerrada se aplica cuando termina la espera del fotograma anterior. La prueba mantiene separados los sorteos de los banderines. No se ha encontrado una llamada de inicio en los guiones y se conserva la imagen fija durante las visitas normales.

## 0.62.43 · Retrato de Elaine en la mansión

Al entrar en la sala 23 se limpian los cuatro objetos del rostro y se deja de dibujar el decorado del vestíbulo. SC 116 espera al final de las frases antes de cada uno de los siete parpadeos. LS 200 muestra 955, 956, 955 y 954 en los pasos 3, 6, 9 y 12. Mantiene los ojos abiertos durante la espera final y conserva la imagen 954 hasta el siguiente parpadeo. La sonrisa aparece tras la pausa de «Tu rostro es demasiado…» y se mantiene hasta que Guybrush termina de contestar.

El [control de la sala 23](research/gobernadora.py) compara las instrucciones con los discos originales. Los 27 pasos del parpadeo son la duración nominal a 30 Hz.

## 0.62.42 · El catalejo y la lente en la isla

El [uso del catalejo](research/optica.md) depende de la sala actual. En la terraza y la cima se observa el panorama. En la presa, mirar o usar el instrumento intacto produce la respuesta genérica de cada verbo. Al abrirlo, la lente permite concentrar el sol sobre la pólvora. El reflejo comienza en el paso 6 y acaba en el 45. La sombra interrumpe la acción en el paso 6.

Los tiempos proceden de los guiones. En la cima, el traje 100 carece de las poses 10 y 11 y se mantiene el último fotograma de la pose 6 durante la espera.

## 0.62.41 · Aves en las cuatro playas, la cima, la presa y el fuerte

Las [dos aves de SC 45](research/aves.md) también vuelan en las tres playas secundarias. Se actualizan cada tres pasos y abandonan la sala al cambiar de escena. El generador de destinos usa el algoritmo del motor con estado independiente. El registro opcional `BIRDS` conserva los sorteos, las posiciones, los destinos, el reloj y las orientaciones. Los guardados anteriores inician el vuelo al entrar o reanudar la escena.

Las pruebas de isla comprueban los límites de las siete zonas y las de depuración comparan dos trayectorias durante 240 pasos tras cargar. `tests/aves.py` busca las dos siluetas en la playa norte. Las salidas de la playa principal y de la presa quedan asociadas parcialmente a la retirada de las aves. El informe suma 1.095 bloques de lógica parciales y 57 sin revisar.

## 0.62.40 · Manipulación de los ídolos

Guybrush se orienta hacia cada uno de los nueve ídolos del [santuario](research/santuario.md). Al cogerlos, o al empujar o tirar de los siete con esa acción, mantiene la pose 11 durante diez pasos antes de responder. El mini-ídolo entra en el inventario al terminar el gesto. Durante el movimiento no se puede sustituir la acción ni guardar una partida a medias.

Las pruebas de `tests/isla.cpp` recorren seis órdenes en cada uno de los nueve objetos. `tests/explanada.py` verifica la pose de espaldas contra los píxeles opacos del traje 1. El informe conserva 59 bloques pendientes porque SC 2 y los objetos de la sala 69 ya tenían asociaciones parciales.

## 0.62.39 · Respuestas del santuario y nombres de los pinchos

La [explanada y el santuario](research/santuario.md) comparten el contador de saludos de la charca. El mono contesta después de oír a Guybrush. La primera mirada decide el orden de los nombres de los tres pinchos. El campo opcional `PINCHOS` conserva la elección. Al cargar una partida anterior se decidirá en el siguiente examen.

Usar la llave en la cabeza, aplicarla a la oreja e intentar usar otro objeto producen resultados diferentes. Se distinguen las dos cuerdas en la nariz, el mini-ídolo y los dos ídolos sin respuesta especial al empujar. Las pruebas nativas cubren las tres asignaciones y las respuestas. La prueba web de la llave incluye dos intentos incorrectos antes de abrir la entrada. Estas mejoras amplían guiones ya asociados y no cambian las cifras de cobertura.

## 0.62.38 · Llave de la cabeza de mono

La [secuencia de la oreja](research/oreja.md) mantiene el último gesto de Guybrush, respeta la máscara de la sala y abre la boca con seis imágenes. El recorrido dura 252 pasos a 30 Hz desde la llegada a la oreja. La prueba nativa de depuración contrasta las capas de las seis poses y el orden de apertura. La prueba web compara el resultado con el objeto 156 de la sala 12.

El [informe](research/bloques.md) distingue 1.590 listados con alguna revisión de 1.649, 1.093 asociaciones parciales entre 1.152 bloques con lógica y 497 datos o terminaciones verificados. Quedan 59 sin revisar. El bucle de LS 200 coincide con la apertura de SC 91. No se ha confirmado una llamada directa a LS 200 ni el uso del cierre de LS 201.

## 0.62.37 · Buitres del mapa de Isla Mono

Al entrar a pie en uno de los cinco sectores se inicia una espera de diez segundos que continúa al salir. En la siguiente entrada a pie, dos buitres cruzan el mapa, regresan en espiral y siguen a Guybrush. La barca conserva su estela y no activa la secuencia. El guardado registra el tiempo, las órbitas y los centros de seguimiento. Las partidas anteriores empiezan sin el temporizador.

[SC 37–41 y SC 96](research/buitres.md) añaden seis asociaciones parciales. Quedan 60 bloques sin revisar y 1.092 con cobertura parcial. El comprobador de referencia verifica las tablas de 128 valores. Las pruebas nativas cubren la cadencia, las interrupciones y el guardado. La prueba web del mapa compara cada pasada con los píxeles del traje 5. Falta medir la reproducción en DOS.

## 0.62.36 · Inicio histórico opcional

F3 o `--historical` reproducen los saludos, el rostro aleatorio y la entrada de cuatro cifras de la [sala 90](research/sala90.md) antes de la presentación de F6. El mirador sigue siendo el inicio predeterminado. La pantalla suspende la partida y conserva el estado de su música. Los textos y las siete cadenas de espacios se editan en `game/dialogues/sala90.json`.

`python research/sala90.py` coteja 16 cadenas y 18 objetos de la copia aportada. La prueba nativa de la isla cubre tiempos y entrada. `python tests/sala90.py` contrasta las dos mitades de la cara en Chromium y comprueba el regreso a la partida. Seis guiones tienen cobertura parcial nueva, incluido el sorteo de SC156 limitado a la escena. El total queda en 1.086 parciales y 66 sin revisar. La comparación de cifras y su mensaje de fallo siguen pendientes, al igual que el cotejo de tiempos y posiciones con DOS.

## 0.62.35 · Inventario contrastado con los ocho discos

El [índice físico](research/bloques.md) separa 466 objetos sin verbos locales y 31 rutinas que solo terminan. Los 1.152 bloques con otras instrucciones incluyen 1.080 con cobertura parcial y 72 sin revisar. Se conservan las listas de datos y terminaciones en el informe de lotes. La revisión de los usos externos de cada objeto sigue en los guiones correspondientes.

## 0.62.34 · Viajeros y préstamo para las mentas

Los [viajeros](research/duelos.md#encuentros-en-el-mapa) comparten el generador de los duelos. Se conservan las rutas y las preguntas agotadas al guardar. Antes de la clase se pueden recibir dos doblones para las mentas si se conoce la necesidad, falta dinero y todavía no se han comprado.

## 0.62.33 · Réplicas y rendición en esgrima

En los [duelos](research/duelos.md), los piratas protestan al oír un ataque de Carla y el jugador recibe el punto. La primera derrota por puntos conserva su frase aunque haya habido rendiciones previas. La lista de opciones, las decisiones del rival y las frases de derrota utilizan el generador guardado de los duelos.

## 0.62.32 · Esgrima y máquina del gimnasio

Los [duelos](research/duelos.md) usan un mismo generador para los ataques del rival, las poses y los seis sonidos de cada intercambio. La [máquina](research/gimnasio.md) activa el efecto 23 al pasar por las marcas de sus ruedas. Falta comparar la cadencia con DOS y unificar los sorteos que todavía dependen de cada escena.

## 0.62.31 · Condiciones de puzles

[Salas y Animaciones](editor/README.md#combinar-condiciones-en-objetos-y-preguntas) permiten exigir todas o cualquiera de hasta ocho condiciones por objeto o pregunta. El inspector de F7 incluye las variables adicionales. Las reglas anteriores conservan su formato. La validación del editor y del generador rechaza nombres repetidos y estados inválidos.

## 0.62.30 · Presentación musical

**F6** y **Presentación** reproducen el [prólogo de SC 149](research/prologo.md), con el tema 110, los once destellos del logotipo, las nubes y las 17 cartelas editables. El ejecutable admite `--prologue`. La partida queda suspendida hasta el final de la música o hasta que se interrumpe la presentación.

En el circo y el acantilado se han reconstruido por separado LS 210 y LS 202. Las pruebas cubren la secuencia breve de la cacerola y el gesto periódico de Bob. No se encontró una llamada inicial a esos dos guiones, que siguen sin activación autónoma en la partida.

El inventario de 1649 bloques registra 1080 parciales y 569 sin revisar. Entre los últimos hay 466 vacíos, 31 con solo el fin de rutina y 72 con otras instrucciones.

## 0.62.29 · Orientación del navegante en las curvas

El motor y el editor calculan la dirección tras tres pasos del actor auxiliar. La regla de proximidad se aplica solo a las cuatro cuevas móviles e incluye los 25 píxeles. La [comprobación de LS 207](research/laberinto.md#dirección-en-las-curvas) documenta las instrucciones x86 y la comparación de 4564 fotogramas de cruce en las cuatro direcciones. La prueba de cámara también distingue las dos poses verticales por sus píxeles en dos posiciones preparadas de la sala 39.

## 0.62.28 · Giro de la cabeza del navegante

El giro empieza al detenerse Guybrush y usa un reloj independiente de la animación del cuerpo. La [prueba de las catacumbas](tests/ruta_pistas.hpp) reconoce las imágenes de la cabeza en la pantalla antes de elegir una cueva. La partida con Herman sigue el perfil sin consultar el inventario para pedir la frase. La otra también comprueba que la explicación coincide con el perfil. El editor reproduce el giro al desplazar la cámara. La comparación con el motor coincide en 226 fotogramas de 320 × 144 en ambos sentidos, con el navegante y sin él. [Guiones y límites de la comprobación](research/laberinto.md#giro-del-navegante).

## 0.62.27 · Seguir las pistas visibles del navegante

Las dos partidas completas eligen las seis salidas del laberinto a partir de los píxeles de la frase del navegante y de «Ir a cueva» en la barra de acciones. La partida con Herman primero vuelve por la entrada al vestíbulo y entra de nuevo. Al ocultar por separado cada pista en pruebas locales, el recorrido se detuvo en la primera sala. [Método y límites](research/laberinto.md#lectura-de-las-pistas-en-pantalla).

## 0.62.26 · Dos partidas completas

La [prueba de recorrido](tests/recorrido.cpp) cubre el regreso con la tripulación y el rescate de Herman desde partidas nuevas. La variante con Carla como primera recluta adelanta la esgrima al tesoro, comprueba que el interludio del escondrijo ocurre una vez y dispara dos veces desde la cima. Se verifica el diálogo del epílogo y el destino del barco tras recargar en otra instancia. La partida principal avanza mediante clics y teclas, sin restauraciones ni saltos de depuración.

[Instrucciones para repetir las dos partidas en Chromium](docs/motor.md#dos-partidas-en-chromium). El recorrido consulta el estado interno para las decisiones y las puertas del laberinto. Sigue pendiente validar esas pistas solo con lo que ve el jugador.

## 0.62.25 · Cartelas de la aventura

Las escenas del barco de LeChuck, la clase de esgrima, la excavación, los viajes con la raíz y el desenlace usan la fuente 4 con el color de cada guion. El segundo interludio del barco inicia la música en negro. Durante la descripción del río, Esc pasa al camarote. La repetición final muestra cinco destellos y la vista aérea cuatro.

La [revisión de las cartelas](research/cartelas.md) incorpora las salidas de las salas 95 y 96 y la entrada de la 95. De los 1649 bloques, 1071 tienen evidencia parcial y 578 están sin revisar. De estos últimos, 466 están vacíos, 31 solo terminan la rutina y 81 contienen otras instrucciones. Estas cifras miden la revisión de los guiones y no permiten estimar un porcentaje de fidelidad.

## 0.62.24 · Ofrecer objetos en el circo

Al pedir un casco, los hermanos aceptan que se les muestre cualquier objeto del inventario visible. Cada hermano responde a los intentos fallidos y solo aprueba la cacerola. La selección usa las mismas ranuras y páginas que el dibujo del panel. Ir a sobre una ranura deja la selección vacía. [Evidencia, pruebas y límites](research/circo.md).

## 0.62.23 · Llamar a la puerta del gimnasio

Ir a permite acercarse sin llamar. Abrir, Usar y el clic derecho inician la llamada. Guybrush se aparta de la puerta, el entrenador abre y se gira para saludar. Si el jugador se marcha sin entrar, el entrenador da la espalda y cierra. Los efectos de apertura y cierre se disparan una vez. [Guiones, pruebas y límites](research/gimnasio.md).

## 0.62.22 · La travesía del Mono del Mar

La parte II conserva la pausa inicial y el título durante la música. La bandera del barco se anima durante la salida. La narración usa la fuente 4 y sus márgenes tanto al zarpar como después de preparar la receta. [Guiones y pruebas de la travesía](research/travesia.md).

La comprobación de textos del barco contrasta 51 entradas de zarpar y 129 del camarote y otras salas de a bordo. La auditoría incorpora parcialmente la entrada y salida de la sala 97 y la entrada de la 87. Registra 1068 bloques parciales y 581 pendientes, de los que 84 contienen lógica más allá del fin de rutina.

## 0.62.21 · Retratos de la taberna

Mancomb y Esteban parpadean en los puntos indicados por el diálogo. Mancomb conserva la risa durante la primera pregunta sobre su nombre. Esteban conserva su expresión al contar la historia del barco salvo cuando se le pregunta por el secreto. [Las 21 llamadas y sus condiciones](research/retratos.md) incluyen los puntos de espera y las diferencias entre respuestas.

La entrada de las dos salas limpia la expresión. Quedan fuera los remapeos de otros modos de vídeo. La auditoría registra 1065 bloques parciales y 584 pendientes, de los que 87 contienen instrucciones más allá de terminar el guion. El importador de la taberna también recupera el rótulo de SC 22. Con `python research/taberna.py --check` se puede comparar la importación y el texto editable sin escribir sobre las ediciones.

## 0.62.20 · El anuncio de la taberna

La oferta del vendedor tiene una ruta normal y una ampliación al pulsar Esc durante la presentación. El rótulo intermitente usa el color, la posición y el texto de SC 22. El vendedor parpadea al ofrecer las respuestas. [Evidencia, límites y pruebas](research/publicidad.md).

La auditoría incorpora LS 202 de la sala 82 y retira la correspondencia previa de LS 201. La insignia se animaba sin haber confirmado una llamada a esa rutina. Permanecen 89 bloques con instrucciones pendientes de revisar.

## 0.62.19 · Primer plano del entrenador

SC 57 muestra la sala 76 cuando el entrenador recuerda a Carla. El primer plano recupera las dos series de parpadeos, la risa y el cambio de expresión durante el relato. El humo usa la variante de disco duro. Esc dentro del primer plano conserva la última frase antes de volver al exterior. Véase [el análisis del gimnasio](research/gimnasio.md).

La prueba nativa de `tests/pueblo.cpp` recorre las pausas de un paso y comprueba los píxeles de los ojos y la cara. `python tests/primer_plano.py` compara una franja de cada expresión en Chromium con el fondo y los objetos 796 y 797 de los recursos editables. La comparación con la ejecución DOS sigue pendiente.

`python research/cobertura.py` actualiza también [los lotes de guiones](research/lotes.json) y `--check` comprueba ambos informes. Hay 1063 bloques con correspondencia parcial en C++ y 586 pendientes. De estos, 466 son registros de objetos sin instrucciones, 31 solo terminan la rutina y 89 contienen lógica por revisar. El informe enumera tanto los grupos repetidos como los casos individuales. Estos recuentos no miden el porcentaje de juego completado.

## 0.62.18 · Avisos de la cocina

En la sala 28, el cocinero visible se detiene al seleccionar la puerta y avisa antes de que Guybrush termine de acercarse. Desde X 520 vuelve a la cocina y cierra la puerta. Entre X 311 y 519 elige otra mesa. El aviso desde dentro espera medio segundo. Sus mensajes se pueden editar en el libro **Taberna** con las claves `kitchenInside` y `kitchenVisible`.

`tests/pueblo.cpp` verifica cinco posiciones, las pausas, la orientación de ambos personajes, el sonido de cierre y el guardado de la espera corta. `tests/taberna.py` comprueba el aviso desde dentro y la cuenta atrás al recargar la partida en Chromium. Véanse [los guiones y los límites del temporizador](research/cortina.md).

## 0.62.17 · El cocinero tras la cortina y el eco del circo

El cocinero espera tras la cortina al seleccionar la puerta de la cocina. Se mantiene detenido al acabar la orden y al guardar y cargar. Otra orden sobre el escenario reanuda el servicio desde esa posición con un nuevo sorteo de mesa. Al volver de la cocina también se reanuda el servicio. Véase [la secuencia en la sala 28](research/cortina.md).

En [el circo](research/circo.md), Guybrush cambia de pose al seguir a los hermanos. Se recuperan tres pausas antes de las instrucciones y cuatro entre las dos frases del eco. La segunda es texto que permanece visible durante la vuelta hacia el cañón. Su posición es aproximada. No se ha encontrado una llamada a LS 210 del circo ni a LS 202 del acantilado, así que las dos rutinas siguen pendientes de evidencia de ejecución.

`tests/pueblo.cpp` cubre el guardado tras cerrar la puerta, el reinicio del recorrido, el casco, las pausas y la omisión de la secuencia del eco. La tabla de trazabilidad recoge 1061 de 1649 bloques con correspondencia parcial. Este recuento no mide la fidelidad total del juego.

## 0.62.16 · Ramas y páginas de conversación

Cada personaje de F7 admite hasta 24 preguntas agrupadas por tema. Los campos opcionales `topic` y `nextTopic` se guardan en cada pregunta. Las conversaciones antiguas comienzan en `inicio` y permanecen ahí al avanzar. El editor permite ordenar preguntas y detecta destinos ausentes o temas inaccesibles sin evaluar las variables. El servidor admite hasta 4 MiB al guardar el reparto para que quepan los diálogos de los 32 actores.

Las pruebas de 0.62.15 cubren también el límite de 24 preguntas, la edición móvil, el cambio de página, la reducción de opciones por una condición, el regreso a `inicio` y la salida con `fin`. La prueba web abre la rama de pistas de Simón en la segunda página. Véase [cómo crear ramas](editor/README.md#crear-ramas-de-conversación).

## 0.62.15 · Conversaciones conectadas con puzles

Cada pregunta de un personaje de F7 admite una condición y un cambio de variable opcionales en `actors[].dialogue.choices[].rule`. El menú numera las opciones visibles de forma consecutiva. El estado cambia al mostrar la respuesta y el inspector recoge los nombres declarados en preguntas y objetos. El límite sigue siendo de tres preguntas por personaje. [Ejemplo del préstamo de la llave](editor/README.md#cambiar-un-puzle-al-conversar).

Las pruebas de edición están en `tests/editor_actores.py`. Para contrastar la ejecución, genera la cabecera con `python tests/animaciones.py --cxx` y compila `tests/actores.cpp` como C++20 incluyendo la raíz y `build/prueba-actores`. La prueba web de 0.62.14 incluye ahora dos formas de abrir el pasadizo, recogiendo la llave o pidiéndosela a Simón.

## 0.62.14 · Puzles en salas personalizadas

Los objetos de F7 pueden exigir una variable activa o inactiva, cambiar otra y mostrar mensajes de éxito o bloqueo. El estado se conserva entre salas hasta cerrar el visor. El panel **Variables** pausa la simulación y permite consultar diez nombres por página. Las condiciones se aplican al interactuar con objetos y no impiden saltar de sala con las flechas de depuración.

El servidor y el generador de C++ comparten la validación en `tools/ramas.py`. Las reglas se guardan en `objects[].rule` en los JSON de salas nuevas. Véase [el ejemplo de la llave](editor/README.md#probar-una-puerta-con-llave). Las variables son booleanas y aún no están conectadas al inventario ni a la historia principal.

Para probarlo, ejecuta `python tests/editor_salas.py` y `python tests/editor_crear.py --cxx`. La segunda prueba genera dos salas en una copia y guarda `recursos.hpp` en `build/prueba-salas`. Compila `tests/prueba_salas.cpp` como C++20 con esa carpeta y la raíz incluidas. Para probar en Chromium, compila el juego web con esta misma cabecera y ejecuta `python tests/visor_salas.py` pasando la carpeta de la web como argumento.

## 0.62.13 · Estado del laberinto, la puerta de Meathook y los banderines

- Los guiones LS 200, 201 y 213 de la sala 39 retiran la entrada y el detalle examinado cuando se sustituye su mitad. El juego conserva el contador de reacciones y admite guardados anteriores con referencias obsoletas. El editor ajusta el selector de entrada al continuar.
- Las puertas 596 y 477 de la casa de Meathook comparten estado. Entrar ya no provoca una segunda apertura al salir. La prueba directa de la puerta interior sitúa la cámara en el umbral. La retirada habitual sigue el guion LS 207.
- Los banderines de Stan usan el algoritmo de dos registros recuperado del intérprete. La prueba incluye repeticiones descartadas. Falta comparar la secuencia completa con DOS, donde también consumen sorteos otros guiones.

Las pruebas de guardado y sustitución están en `tests/mapas_laberinto.cpp`. La prueba de cámara comprueba además cuatro escenarios de cambio o conservación de la entrada. `tests/pueblo.cpp` cubre las puertas y los sorteos. La puerta 713 del gimnasio sigue pendiente porque la secuencia de entrenamiento no ofrece control libre.

## 0.62.12 · El navegante y la luz en el editor

La simulación de cruces admite la cabeza del navegante y una puerta de entrada opcional. Al continuar se conservan el destino de la guía, la semilla y la fase de luz. La cámara aplica las máscaras de profundidad y los ciclos de paleta. Los fondos y piezas actuales no usan los seis índices afectados. Las muestras de color permiten observar el ciclo.

Se contrastaron 81 cruces y 4564 fotogramas de movimiento en 40 combinaciones siguiendo el procedimiento de 0.62.11 con el argumento `guide` y el archivo `guide-expected.txt`. Para comparar la imagen, compila `tests/camara_laberinto.cpp` en C++20 con la raíz y el directorio de `recursos.hpp` del juego como rutas de inclusión. Ejecuta `python tests/camara_laberinto.py <ejecutable>` con Playwright y Chromium. Se compararon 226 fotogramas completos de 320 × 144 en ambos sentidos, con guía y sin ella. Los seis índices se prueban además en una copia en memoria. La referencia de estas pruebas es el motor C++ propio. Falta comparar la cadencia con DOS.

## 0.62.11 · Cruces del laberinto en el editor

En **Caminos → Simular cruce** se elige un origen y el paso superior o inferior. El editor reproduce la marcha y la cámara de 320 × 144, cambia la pieza abandonada y permite encadenar cruces con la nueva semilla. La prueba usa un personaje sin guía y sin puerta inicial. Se conserva la prueba estática de rutas.

Para contrastar los pasos, ejecuta `python tests/editor_laberinto.py --cxx`, compila `tests/mapas_laberinto.cpp` con C++20 incluyendo la raíz y `build/prueba-laberinto`, y compara la salida del ejecutable con el argumento `cross` con `build/prueba-laberinto/cross-expected.txt`. El contraste incluye el estado de las dos piezas, la cámara, la posición, la orientación, la escala, el reloj de animación, el movimiento y la semilla.

## 0.62.10 · Orden de capas y recorrido en el editor

En [el laberinto](editor/README.md#laberinto) se puede cambiar el orden de las imágenes dentro de cada pieza. El orden y la posición se guardan juntos. **Probar ruta** muestra a Guybrush sobre las zonas activas de la combinación, con reproducción, pausa y avance manual. La vista usa los vértices en edición. La prueba conserva la pareja seleccionada durante todo el recorrido.

## 0.62.9 · Preguntar directamente por el lugar de la boda

El [diálogo con Bob](research/bob.md) permite preguntar dónde se celebra la boda desde el primer menú que la menciona. Si Guybrush aún desconoce quién se casa, se intercalan dos frases. Un clic sobre la escena permite partir una vez conocido el destino. Se han recuperado los gestos de Bob y el sorteo de sus protestas.

El análisis de los menús descarta el acceso normal a la despedida anticipada que se había probado de forma aislada en 0.62.8. Hay 1.058 de 1.152 bloques con lógica revisados parcialmente y 94 pendientes de revisión.

## 0.62.8 · Salida del gimnasio, ventana rota y Bob

Tras la [clase de esgrima](research/gimnasio.md), Guybrush vuelve a la puerta del gimnasio. El cierre y el comentario final se separan por una pausa. En el vestíbulo, la ventana rota admite cinco acciones tras conseguir el ídolo. Se puede seguir pulsando en el resto de la puerta.

En el acantilado se ha recuperado la respuesta al mirar a Bob y el inicio de su conversación para el caso de control libre con la botella. La llegada normal sigue iniciando la charla automáticamente. La prueba aísla la salida de LS 204 sin conocer el lugar de la boda. Queda por determinar si se puede alcanzar esa rama con las opciones visibles del original.

Hay 1.057 de 1.152 bloques con lógica revisados parcialmente y 95 pendientes de revisión. Esta cifra mide la trazabilidad de los guiones, sin valorar la fidelidad de cada escena.

## 0.62.7 · El ataque 33 y el sorteo de insultos

El [análisis del intérprete](research/duelos.md) confirma que el ataque 33 de Carla es posible y carece de réplica ganadora. El [generador en C++](engine/core/random.hpp) reproduce el cálculo del original al elegir insultos. Se guardan los dos registros para continuar la secuencia tras cargar una partida. Las demás escenas siguen usando generadores independientes.

La [prueba de referencia](research/sorteo_duelos.py) comprueba 512 sorteos y la inicialización de la tabla. La prueba nativa examina las 21 opciones frente al ataque 33, y la prueba web de Carla incluye una derrota parcial seguida de la victoria. La prueba de la cárcel también distingue la puerta de la zona contigua que lleva a la misma salida. Hay 1.055 de 1.152 bloques con lógica revisados parcialmente y 97 pendientes.

## 0.62.6 · Los duelos del camino y de Carla

El gimnasio y los duelos comparten las ocho variantes de esgrima. Los dos primeros puntos no decisivos añaden tres y dos intercambios respectivamente. El juego conserva ese avance al guardar. Al pedir una repetición, el rival cita el ataque sin cambiar el turno. El perdedor mantiene la postura de derrota durante la rendición.

La [comparación de las frases](research/contrastar_duelos.py) comprueba los 37 ataques y las 21 respuestas. La [prueba del pueblo](tests/pueblo.cpp) sigue los dos desplazamientos de cada punto, las posturas, los sonidos y el cierre. Los [detalles de la secuencia](research/duelos.md) recogen las decisiones de temporización y compatibilidad. Con SC 82, 83 y 112 hay 1.054 de 1.152 bloques con cobertura parcial (91,5 %). Quedan 98 por revisar.

## 0.62.5 · Salida de casa de Meathook

Guybrush vuelve andando hasta la puerta tras la conversación. Cuando Meathook se une a la tripulación, sale del encuadre y se despide desde la parte alta de la casa. La cámara acompaña a Guybrush hasta la salida. De vuelta en la costa, la puerta se cierra tras dos pasos del motor y vuelve a poder abrirse.

La [prueba del pueblo](tests/pueblo.cpp) comprueba la marcha, las dos últimas réplicas, el cierre y el sonido de la puerta. La [prueba web](tests/meathook.py) vuelve a entrar tras el reclutamiento. El bloque OC 477 sigue pendiente porque estas salidas las dirigen SC 60, LS 205 y LS 207. Se mantienen 1.051 bloques con cobertura parcial y 101 por revisar.

## 0.62.4 · La clase de esgrima

Guybrush practica cinco intercambios solo antes de que aparezca la máquina. Durante las veinte rondas de práctica se oyen los choques de las hojas y el instructor alterna cinco órdenes. Las dos pausas con carteles separan la práctica de la demostración final. Leer el cartel exterior evita que el instructor pregunte por él al negociar el precio.

La [prueba del pueblo](tests/pueblo.cpp) cuenta las rondas, comprueba los sonidos, el cobro y las réplicas aprendidas. La [prueba web](tests/puente.py) observa el movimiento de los combatientes y la señal de audio entre los carteles. Los [guiones del gimnasio](research/gimnasio.md) aportan la secuencia de referencia. Con SC 139 hay 1.051 de 1.152 bloques con cobertura parcial (91,2 %). Quedan 101 por revisar.

## 0.62.3 · Una alternativa a la invitación

De camino a la iglesia, se puede elegir Usar, seleccionar la botella mágica de seltz y pulsar sobre el espectro. Guybrush se acerca y lo rocía sin pasar por las preguntas. Mirar la botella recupera la descripción del líquido. En la conversación normal vuelve a caminar cuando intenta despedirse y el espectro lo detiene.

La [prueba de depuración](tests/debug.cpp) recorre la animación y comprueba la conservación de la botella tras guardar y cargar. La [prueba web](tests/boda.py) compara las dos rutas desde la misma partida. Con OC 116 hay 1.050 de 1.152 bloques con cobertura parcial (91,1 %). Quedan 102 por revisar.

## 0.62.2 · Los doblones de la máquina

Tras romper la máquina en el astillero, se pueden recoger dos doblones antes de usar la cerveza de raíz. Se retira el montón 926 y se borran las siete marcas de gasto. El sufijo opcional `@COINS` conserva la recogida al guardar durante el combate, incluso si LeChuck ha enviado a Guybrush a otra sala. Las partidas anteriores conservan ambos montones.

SC 126 coloca a Guybrush en (297,106), el punto de interacción de 926. El montón 927 requiere ir a (232,111). SC 122 cancela la acción en cuanto detecta movimiento y lanza SC 124. El motor inicia el golpe directamente. Queda comprobar en DOS si llega a verse un paso de Guybrush y si se puede alcanzar el montón en otra circunstancia.

Con OC 926 y 927, hay 1.049 de 1.152 bloques con cobertura parcial (91,1 %). Quedan 103 por revisar.

## 0.62.1 · El disparo del circo

El clic derecho permite examinar los objetos ante los hermanos. Al usar la cacerola, Guybrush se la prueba. Usar la carne o el pescado ya no inicia la demostración.

La [prueba del pueblo](tests/pueblo.cpp) sigue los 22 pasos del vuelo de LS 203. Comprueba el relevo de los sonidos 61 y 62, la retirada de la cacerola tras el aterrizaje y la vuelta de la música con la primera respuesta de los hermanos. La [prueba web](tests/circo.py) compara los píxeles de la caída con la pose final del traje 40.

Cada espera de un ciclo del guion se traduce en un paso del motor a 30 Hz. Queda medir la duración real en DOS. Con LS 203 hay 1.047 de 1.152 bloques con cobertura parcial (90,9 %). Quedan 105 por revisar.

## 0.62.0 · Una partida del mirador al final

La [prueba nativa](tests/recorrido.cpp) crea una partida nueva como la aplicación. Completa las tres pruebas, reúne a Otis, Meathook y Carla, compra el Sea Monkey a crédito y continúa hasta derrotar a LeChuck. Comprueba que se puede guardar y volver a cargar el estado final. La partida principal avanza con clics y teclas, sin F8 ni restauraciones intermedias.

La [verificación de GitHub](https://github.com/fidow/isla-engine/actions/runs/49978660340) pasó en las cuatro plataformas nativas y en web. Se comprobaron los dos paquetes de macOS, incluida la arquitectura de cada ejecutable dentro de `isla.app`. No se ha comprobado el arranque en equipos Mac de usuarios ni la distribución notarizada. El flujo dejó los paquetes como artefactos sin publicar una release.

En local, el recorrido compilado con Emscripten desde el ZIP de fuentes pasó en Chromium. También pasaron las pruebas web de camino, circo, crédito, Carla, grog, viaje, cañón y desenlace. Las siete huellas del manifiesto de GitHub coinciden con los archivos descargados. Al comparar compilaciones locales y de GitHub, el binario WebAssembly coincide byte a byte. Los ejecutables de Windows y Linux difieren. Queda aislar las diferencias entre entornos.

En el mapa se puede alcanzar a un pirata aunque su posición caiga unos píxeles fuera de la zona transitable. Al llamar a la puerta del gimnasio se oyen los cinco golpes de LS 200 antes de la respuesta.

La cobertura parcial alcanza 1.046 de 1.152 bloques con lógica (90,8 %). Quedan 106 por revisar. El recorrido comprueba una combinación de decisiones y consulta el estado del motor para elegir acciones. Falta comparar la presentación y las rutas alternativas con la edición DOS.

## 0.61.97 · Del embarque al desenlace

El cañón conecta la cubierta del Sea Monkey con el vuelo a Isla Mono. Se puede quemar la receta, cortar una mecha, cargar la boquilla y usar la cacerola. El guardado conserva la preparación antes de encender la mecha.

La prueba nativa [recorrido](tests/recorrido.cpp) arranca en el embarque y juega hasta el final. Comprueba en copias separadas el disparo en vacío, el intento sin pólvora y el uso de la cacerola como atajo. Queda enlazar el mirador con el embarque.

La cobertura parcial alcanza 1.045 de 1.152 bloques con lógica (90,7 %). Quedan 107 por revisar. [Guiones y límites de la comprobación](research/canon-barco.md).

## 0.61.96 · Del vuelo al desenlace

La prueba nativa [recorrido](tests/recorrido.cpp) completa una partida desde el vuelo de la tercera parte hasta derrotar a LeChuck. Solo usa depuración para iniciar el capítulo. Recorre las catacumbas consultando la salida que señala el motor y comprueba que se puede guardar y cargar el final. Falta enlazar las dos primeras partes y verificar las indicaciones visuales del navegante.

Al saltar con F8 a «Regreso con el mini-ídolo» o «El segundo folleto», la barca espera en la playa norte. Antes quedaba en la playa oriental y se podía quedar atrapado al salir de la aldea.

La cobertura parcial sigue en 1.036 de 1.152 bloques con lógica (89,9 %). Esta prueba enlaza acciones ya contabilizadas.

## 0.61.95 · Del vuelo a la cabeza del navegante

La prueba nativa de recorrido sigue una partida desde el vuelo de la tercera parte hasta la entrega de la cabeza del navegante. Tras iniciar el capítulo solo utiliza órdenes del jugador. Verifica que se puede guardar y cargar si los aldeanos entregan la cabeza antes del intercambio con Herman. Se mantiene la exigencia de la llave para abrir la boca gigante.

La cobertura parcial sigue en 1.036 de 1.152 bloques (89,9 %). Esta prueba enlaza puzles ya contabilizados y comprueba su progresión.

## 0.61.94 · El lanzamiento de la cima

La orientación del artefacto de la terraza determina la trayectoria de la roca. La posición 2 hunde el barco y la 4 hace caer fruta en la playa. El montón permite reponer la roca y repetir el lanzamiento. El guardado conserva el hueco, la variante de roca y las consecuencias de cada impacto.

La cobertura parcial alcanza 1.036 de 1.152 bloques con lógica (89,9 %). Quedan 116 por revisar.

## 0.61.93 · El quitagrapas entre capítulos

El objeto recogido en la mansión sigue disponible en el barco y en Isla Mono. Sirve como metal para la piedra de mechero. Si se usa la cacerola con él cuando se tiene la receta incompleta, se pierde sin aportar ingredientes. Esa decisión se conserva al guardar y cargar.

La cobertura parcial sigue en 1.030 de 1.152 bloques (89,4 %). Se han ampliado los objetos 892, 176 y 163.

## 0.61.92 · Piedra de mechero

Se puede encender la pólvora de la presa golpeando la roca con la bala, la brújula o el catalejo cerrado. El inventario recuerda el primer objeto al cambiar de página. Si Guybrush está lejos, la carga se conserva.

La cobertura parcial sigue en 1.030 de 1.152 bloques (89,4 %). Esta versión amplía el comportamiento del objeto 163, ya contabilizado por sus acciones de mirar y recoger.

## 0.61.91 · Del fuerte a la presa

El cañón deja al descubierto la pólvora y la bala. En el cauce se puede cargar la presa y encender la pólvora con la lente del catalejo. La explosión devuelve a Guybrush al mapa central y permite recoger la cuerda en la charca. El guardado distingue el puñado del inventario de la carga que queda en la presa.

La cobertura parcial alcanza 1.030 de 1.152 bloques con lógica (89,4 %). Quedan 122 por revisar.

## 0.61.90 · Nombres en los mapas

El mapa de Isla Mono muestra primero el nombre de Guybrush y luego el del mono si está presente. Al apuntar a un personaje o destino, su nombre tiene prioridad. El cauce cambia de nombre cuando vuelve el agua. En Mêlée se recuerda la visita al astillero aunque todavía no se pueda negociar con Stan.

La cobertura parcial alcanza 1.021 de 1.152 bloques con lógica (88,6 %). Quedan 131 por revisar.

## 0.61.89 · Navegación en Isla Mono

Al seleccionar una salida o un destino del mapa, el protagonista recorre hasta cuatro píxeles por paso. Al pulsar terreno libre vuelve a uno. El movimiento respeta los puntos intermedios de la ruta y mantiene el ritmo de animación. Mientras la barca se mueve deja una marca cada tres pasos. Cada una conserva su posición y orientación durante ocho pasos y usa los colores de la estela del traje 4.

La cobertura parcial alcanza 1.019 de 1.152 bloques con lógica (88,5 %). Quedan 133 por revisar. En las cinco salidas del mapa se contabiliza la retirada de la estela, pendiente de verificar el resto de sus instrucciones.

## 0.61.88 · Interrumpir a los hermanos en el circo

La discusión recorre cuatro grupos y repite el estribillo al final de cada uno. Las cinco opciones empiezan a la altura 145, con ocho píxeles por fila. Al elegir, los hermanos se giran y se acercan mientras Guybrush habla. La llama espera antes de cambiar de imagen y la música de la carpa se detiene al volver al claro.

La cobertura parcial alcanza 1.009 de 1.152 bloques con lógica (87,6 %). Quedan 143 por revisar. La entrada de SC 32 en este recuento corresponde al menú de la carpa.

## 0.61.87 · Sonidos del barco fantasma

El guardia ronca al ritmo de las letras que aparecen sobre él. Las alas de los pollos controlan el efecto 58. Al trabajar en el cajón se detienen los aleteos, suenan los golpes de LS 205 y, después de abrirlo, se reproduce la partitura 53. La pausa final se calcula con la duración de la partitura.

La cobertura parcial alcanza 1.005 de 1.152 bloques con lógica (87,2 %). Quedan 147 por revisar.

## 0.61.86 · Destellos del collar en el barco fantasma

Las seis salas del barco usan el traje 51 con un ciclo de brillo independiente de los pies. Cada ciclo elige la pista de reposo o de marcha y espera un intervalo variable antes de volver a elegir. Al cambiar de sala se descarta la animación anterior. El efecto de ponerse el collar se reproduce por separado.

La cobertura parcial alcanza 1.004 de 1.152 bloques con lógica (87,2 %). Quedan 148 por revisar. El recuento incluye el cierre del efecto en las seis salidas. Las demás instrucciones de esas salidas todavía requieren contraste.

## 0.61.85 · Respuestas del navegante

En el acantilado, el primer plano del navegante usa las cuatro filas de SC 137 y la selección de LS 204. El resaltado y el clic comparten los mismos límites. Las súplicas y amenazas se cuentan cuando Guybrush termina de hablar, también al adelantar la conversación.

La cobertura parcial alcanza 996 de 1.152 bloques con lógica (86,5 %). Quedan 156 por revisar.

## 0.61.84 · Conversaciones en salas propias

El editor permite añadir un saludo y hasta tres preguntas por personaje. F7 permite acercarse, preguntar, leer la respuesta y volver a preguntar o terminar. La conversación queda en el JSON de la sala personalizada y se compila en C++.

El recuento de guiones originales sigue en 995 de 1.152 bloques con cobertura parcial (86,4 %). Quedan 157 por revisar.

## 0.61.83 · Sugerencias al mover el cursor

Al apuntar a un objeto se ilumina la acción sugerida. El verbo seleccionado se mantiene. Las puertas cambian la sugerencia al abrirse y el título descarta destinos incompatibles con Hablar a o Dar. Ir a omite el nombre de los objetos de inventario.

La cobertura parcial alcanza 995 de 1.152 bloques con lógica (86,4 %). Quedan 157 por revisar.

## 0.61.82 · Órdenes en Isla Mono

La orden sobre los verbos usa el nombre del objeto elegido en la bolsa de la isla y el destino bajo el cursor. Incluye las cuerdas de la grieta, la comida del mono, los regalos en la aldea y los objetos del barco fantasma. La brújula conserva su preposición especial en el camarote mientras la llave siga en la pared.

La cobertura parcial sigue en 994 de 1.152 bloques con lógica (86,3 %). Se han ampliado guiones ya registrados.

## 0.61.81 · Órdenes de inventario

La fila sobre los verbos muestra el objeto elegido, la preposición y el destino bajo el cursor en la costa y el barco. Al cambiar de verbo se borra la selección anterior. Las etiquetas de inventario y los títulos usan la misma lista de objetos visibles, incluido el saldo en doblones y los estados de las jarras.

La cobertura parcial alcanza 994 de 1.152 bloques con lógica (86,3 %). Quedan 158 por revisar.

## 0.61.80 · Acciones imposibles

Guybrush da una pista al intentar una de las doce órdenes del loro sobre otro objeto. El panel permanece disponible. En la playa avisa si los plátanos están fuera de alcance. Las respuestas comunes se editan en el libro Guybrush · Acciones imposibles. La calle alta, las puertas de la tienda y el callejón también responden a órdenes sin efecto.

La cobertura parcial llega a 990 de 1.152 bloques con lógica (85,9 %). Quedan 162 por revisar.

## 0.61.79 · Usar las puertas

La orden Usar decide entre abrir y cerrar al terminar la aproximación. Se aplica a las quince entradas de objeto de SC 31, incluidas las restricciones de la cocina y la llamada al instructor. Tras la entrega del ídolo, las dos caras de la puerta de la choza comparten el estado guardado. Para atravesarla, usa Ir a.

La cobertura parcial alcanza 989 de 1.152 bloques con lógica (85,9 %). Quedan 163 por revisar.

## 0.61.78 · Reanudar las frases del tendero

Guardar durante el saludo o un comentario espontáneo conserva la página y el tiempo restante. La siguiente frase aleatoria también coincide con la de una partida sin interrupciones. El guardado recuerda si el tendero ya transmitió el recado. Las pruebas comparan ambas partidas paso a paso y comprueban en el navegador la frase visible al recargar.

La cobertura parcial sigue en 988 de 1.152 bloques con lógica (85,8 %).

## 0.61.77 · Entrada a la tienda y campanilla

La presencia del tendero se decide al entrar y se conserva al cargar. La bienvenida distingue el intento de salir sin pagar y los recados pendientes. La campanilla tiene dos esperas, una respuesta diferente si ya se usó y una vuelta al mostrador que desemboca en el menú de compra. Escape permite saltar el recorrido a partir del primer saludo.

Las mejoras amplían bloques ya registrados. La cobertura parcial se mantiene en 988 de 1.152 bloques (85,8 %).

## 0.61.76 · Salir sin pagar

Si Guybrush intenta llevarse un artículo sin pagar mientras el tendero está fuera, el tendero regresa y lo acompaña al mostrador. Las respuestas distinguen si sigue en curso el recorrido hacia la casa de Carla y cuántas veces lo interrumpió Guybrush. La compra requiere una elección en el menú. El saldo se mantiene hasta entonces.

La mejora amplía LS 204, ya contado en el índice. La cobertura parcial se mantiene en 988 de 1.152 bloques (85,8 %).

## 0.61.75 · Dar objetos al tendero

Dar la pala pendiente de pago abre el menú de compra. Después de pagar, el tendero rehúsa la devolución y Guybrush conserva la pala y sus doblones. La nota de crédito, la menta y el dinero tienen respuestas propias. Si el jugador espera, el tendero hace comentarios que permiten seguir usando el inventario.

El índice registra cobertura parcial de 988 de 1.152 bloques con lógica (85,8 %). Quedan 164 por revisar.

## 0.61.74 · Excavación del tesoro

La secuencia distingue los gestos del hallazgo, la vuelta a la pala y el cierre. Los efectos 59 y 60 acompañan la animación. Escape omite la parte central y conserva la vuelta de la cámara y la entrega de la camiseta después del gesto final. La sincronización del sonido con los dibujos es aproximada.

Hay 985 de 1.152 bloques con cobertura parcial (85,5 %). Quedan 167 con lógica sin revisar.

## 0.61.73 · Luciérnagas en el bosque

Los veinte claros muestran dos luciérnagas con trayectorias independientes y destellos que dependen de la distancia a Guybrush. Al cargar la partida vuelven a iniciar el vuelo. Su generador de números aleatorios es independiente del de los diálogos.

Hay 984 de 1.152 bloques con lógica parcialmente cubierta (85,4 %). Quedan 168 por revisar.

## 0.61.72 · Camino del circo

Al cruzar hacia la carpa desde la derecha, Guybrush se detiene una vez en la curva y espera otra orden. Al volver hacia el mapa puede cruzar sin detenerse. La partida conserva el desplazamiento de la cámara si se guarda durante la parada.

El índice registra cobertura parcial en 982 de 1.152 bloques con lógica (85,2 %). Quedan 170 por revisar.

## 0.61.71 · La cacerola en el circo

Al darle un objeto equivocado a un hermano responde el elegido. Guybrush muestra la cacerola en la mano hasta que Alfredo termina de hablar. Después la retira y conserva el objeto hasta el final del número. Al regresar a la carpa se reinician las animaciones de los hermanos.

El índice registra 980 de 1.152 bloques con cobertura parcial (85,1 %). Quedan 172 bloques con lógica sin revisar.

## 0.61.70 · Los tres folletos de Stan

Los tres títulos ya estaban en el inventario. Ahora el clic derecho en el poblado lee el folleto incluso con «Dar» activo y cancela la selección anterior. En la isla habla Guybrush. La entrega retira solo el folleto de navegación. El barco y la isla comparten la definición de los tres objetos.

La auditoría reconoce las comillas de los listados y contrasta nueve entradas de verbo con el catálogo de textos. Hay 979 de 1.152 bloques con cobertura parcial (85,0 %). Los 173 restantes contienen lógica sin revisar. Sigue pendiente contrastar el uso de cada folleto con otros objetos.

## 0.61.69 · Animaciones nuevas y personajes en salas personalizadas

El editor crea acciones y capas a partir de los dibujos de cada traje. La composición de una sala admite hasta 32 personajes con posición y acción propias. El compilador incorpora los trajes utilizados en las salas del visor y F7 reproduce las pistas. Queda incorporar comportamiento e interacción a estos personajes. La cobertura de la lógica se mantiene en 976 de 1.152 bloques (84,7 %).

## 0.61.68 · Editor de animaciones

El [editor de animaciones](http://127.0.0.1:8139/animaciones) abre los 120 trajes extraídos. Permite reproducir las capas de una acción, sustituir imágenes, duplicar, reordenar y quitar pasos, cambiar la repetición y arrastrar una imagen con el ratón o el dedo. Al guardar se modifica el JSON que usa el compilador y se crea una copia de la versión anterior.

La previsualización usa el color de la imagen PNG y la cadencia estándar del actor. Las escenas pueden modificar la paleta, el ritmo, la escala y las capas. La cobertura de la lógica se mantiene en 976 de 1.152 bloques (84,7 %).

## 0.61.67 · Capas y caminos del laberinto

En el editor de salas se pueden añadir y retirar capas de una pieza, elegir sus zonas transitables y previsualizar los cambios. Las puertas se pueden mover y se conservan al editar la composición. El editor verifica caminos y puertas con cada pareja compatible antes de guardar las zonas.

En la prueba de 40 combinaciones, las 2.440 filas de rutas y marcas de zona del editor coinciden con el motor C++. La cobertura de la lógica del juego se mantiene en 976 de 1.152 bloques (84,7 %).

## 0.61.66 · Vuelo a la isla

F8 → Isla → 1 comienza en el mar con el traje 83. La secuencia aplica los veinte pares de altura y escala del listado antes del título de la parte III. Esc salta el vuelo y el título por separado. El inventario visible al levantarse en la playa se compara antes y después de guardar. La transición desde la cubierta hasta el inicio del vuelo sigue pendiente. La duración de cada cuadro y la alternancia de imágenes requieren contraste con DOS.

El índice registra 976 de 1.152 bloques con lógica parcialmente implementados (84,7 %). Quedan 176 por revisar.

## 0.61.65 · Los cinco plátanos

El inventario permite desplegar el grupo para examinar o entregar cada unidad por separado. El mono recibe el plátano seleccionado cuando Guybrush termina de acercarse. El guardado recuerda qué unidades se entregaron y conserva la cantidad de las partidas antiguas. La agrupación y las etiquetas de procedencia son ayudas de la interfaz propia.

El índice registra 973 de 1.152 bloques con lógica parcialmente implementados (84,5 %). Quedan 179 por revisar.

## 0.61.64 · Herman en el fuerte

La visita distingue el catalejo de la lente y las dos posiciones de llegada. Al volver al fuerte cambian el saludo y las respuestas. F8 permite simular la condición previa del encuentro. Queda integrar el suceso que la activa en una partida normal y contrastar gestos y tiempos.

Se corrige la pérdida del historial al guardar después de conocer a Herman en la playa o en la explanada. Los guardados antiguos que omitieron la conversación conservan la visita, pero no permiten reconstruir las elecciones.

El índice registra 969 de 1.152 bloques con lógica parcialmente implementados (84,1 %). Quedan 183 por revisar.

## 0.61.63 · El catalejo recuerda el estado del barco

La terraza y la cumbre consultan la misma marca que el regreso con Herman. Si el barco se ha hundido, las tres primeras vistas describen los restos. El menú de prueba de ambas salas incluye **Barco hundido** en la séptima fila. El suceso del hundimiento sigue pendiente.

Se completan variantes de un bloque ya contado. La cobertura parcial se mantiene en 966 de 1.152 bloques (83,9 %).

## 0.61.62 · Una visita para tres playas

Herman se acerca tras el primer desplazamiento de Guybrush. La visita ocurre una sola vez entre las tres playas y se conserva al cargar. El saludo depende de la playa y del estado del barco. Se aprovecha la marca del regreso con Herman. Queda implementar el suceso del hundimiento y comparar los gestos y tiempos con DOS.

El índice registra 966 de 1.152 bloques con lógica parcialmente implementados (83,9 %). Quedan 186 por revisar.

## 0.61.61 · Herman ante la cabeza de mono

La explanada comparte con la cima y la charca el historial de preguntas. Al llegar sin el mono, la proximidad al objeto 140 y el centro de la cámara activan la aparición. Si Guybrush ya pasó de la posición 700, ambos caminan hasta sus marcas. La visita queda descartada si el mono acompaña al jugador. La partida conserva ambas esperas y el resultado del encuentro.

El índice registra 964 de 1.152 bloques con lógica parcialmente implementados (83,7 %). Quedan 188 por revisar. El recorrido usa el caminante del motor y la cámara sigue directamente a Guybrush. Falta comparar la trayectoria y el desplazamiento de la cámara con DOS.

## 0.61.60 · Herman en la cima y en la charca

Herman espera a que Guybrush empiece a caminar y se detenga antes de acercarse. En la cima espera también al final del rebote. Cada lugar conserva su propia visita. El orden de los encuentros determina si Herman se despide enseguida o se presenta. El guardado recuerda las preguntas, las visitas y las esperas pendientes.

El índice registra 961 de 1.152 bloques con lógica parcialmente implementados (83,4 %). Quedan 191 por revisar. El guion común ya tiene textos editables. Falta integrar sus apariciones en otras salas y cotejar las rutas y gestos con DOS.

## 0.61.59 · Persecución sobre Mêlée

La descripción del rival ya no detiene los 272 pasos de reacción. Al perder el turno la frase desaparece en el quinto paso del reintento. Los cinco vuelos del mapa y los reintentos comparten un cálculo de distancia y escala. La persecución espera a que salgan de pantalla los restos de la iglesia.

Se profundizó en bloques existentes. La cobertura se mantiene en 956 de 1.152 bloques con lógica parcialmente implementados (83,0 %). Quedan por medir en DOS la velocidad del desplazamiento a escala y los tiempos de los rótulos.

## 0.61.58 · Cuatro destinos en el desenlace

Los reintentos recuperan el vuelo sobre el mapa, el descenso del traje 102 y la llegada del rival al cambiar de sala. Se puede examinar al rival y resolver el puzle en los cuatro destinos. El guardado conserva el escenario y la secuencia de viajes. Las partidas antiguas siguen en el astillero.

El índice registra 956 de 1.152 bloques con lógica parcialmente implementados (83,0 %). Quedan 196 por revisar. La selección usa un generador propio reproducible. Quedan por contrastar los tiempos del vuelo y la cámara con DOS.

## 0.61.57 · De la puerta al altar

En la última visita a la iglesia, Guybrush entra por la izquierda y se detiene antes de la lectura. Tras la objeción, el novio se vuelve hacia él y la cámara cambia de plano después de diez ciclos de marcha. En el primer plano los dos avanzan juntos desde sus posiciones de entrada. El novio habla al terminar ambos recorridos.

El [contraste de los guiones](research/iglesia.md) abarca los dos planos, las cuatro opciones y el plazo para contestar. Quedan por medir la duración del giro y la velocidad inicial del novio. Se profundizó en bloques existentes. La cobertura se mantiene en 952 de 1.152 bloques con lógica parcialmente implementados.

## 0.61.56 · Salida del invitado

El invitado del traje 105 cruza la iglesia al terminar o saltar la lectura de la ceremonia. La respuesta del jugador puede empezar antes de que salga de plano. Se usan las posiciones de los objetos 820 y 819, la máscara de la sala y las cuatro imágenes de la pose 8. Queda medir la cadencia en DOS.

El índice registra 952 de 1.152 bloques con lógica parcialmente implementados (82,6 %). Quedan 200 por revisar.

## 0.61.55 · Música y última respuesta

La música 117 comienza con la frase de Elaine sobre el romanticismo. Durante las dos preguntas se guarda el tiempo musical y el sintetizador reconstruye las notas activas al cargar. La respuesta elegida conserva el gesto de Elaine hasta terminar de leerse. El último aviso de los créditos alterna un segundo visible y dos en negro con el tema 100 en bucle.

Se ha profundizado en guiones ya registrados. La cobertura se mantiene en 951 de 1.152 bloques con lógica parcialmente implementados (82,6 %). Quedan 201 por revisar. La reconstrucción sonora tiene resolución de un paso del juego y no reproduce las colas de notas del ciclo anterior al cargar justo en el inicio del bucle.

## 0.61.54 · El retrato de Elaine y Guybrush

Los gestos de la sala 89 siguen las réplicas y las pausas de la conversación. Los fuegos del fondo cambian de color mientras se muestran las últimas preguntas. Las respuestas vuelven a sus franjas de diez píxeles. La primera opción de la última pregunta admite pulsar cualquiera de sus dos líneas. El comentario sobre Stan termina antes de cambiar de plano.

El índice registra 951 de 1.152 bloques con lógica parcialmente implementados (82,6 %). Quedan 201 por revisar. El comienzo de la música y el instante en que desaparece el gesto de Elaine aún difieren del guion original.

## 0.61.53 · Fuegos artificiales del final

La secuencia del cielo utiliza el traje 113 y los efectos 17 a 20. Tras los tres estallidos iniciales cambian la posición, el dibujo, la orientación, la paleta y la pausa. El sonido continúa fuera de plano durante el reencuentro y la escena de Stan. La animación avanza durante los diálogos y las preguntas finales.

El índice registra 946 de 1.152 bloques con lógica parcialmente implementados (82,1 %). Quedan 206 por revisar. Falta comparar la cadencia y la mezcla de los efectos con DOS.

## 0.61.52 · El sendero de Carla

Al llegar a la residencia de Carla se descubre el atajo del mapa. Desde el cruce se puede volver directamente a la casa, también durante el seguimiento del tendero. Los regresos desde la casa y desde el tesoro recorren el sendero hasta el cruce. Al salir de la residencia, cualquiera de los tres tripulantes puede activar la primera escena del escondrijo.

La visita deja dos pasos de pausa en el interior antes del saludo. Guybrush recupera el control al volver al exterior mientras el tendero se marcha. El índice registra 944 de 1.152 bloques con lógica parcialmente implementados (81,9 %). Quedan 208 por revisar.

## 0.61.51 · La visita a Carla

Al seguir al tendero hasta casa de Carla, Guybrush se esconde y la cámara pasa al interior. La primera visita y la siguiente tienen conversaciones distintas. Si se interrumpe antes de terminar los dos saludos, se conserva la primera rama. Al volver al exterior, el tendero sale por el lado derecho.

El índice registra 942 de 1.152 bloques con lógica parcialmente implementados (81,8 %). Quedan 210 por revisar. Falta comparar la cadencia y la recuperación del control durante la salida con la versión DOS.

## 0.61.50 · Seguir al tendero

Al salir el tendero de la tienda, Guybrush puede seguirlo por la calle alta, el pueblo, el muelle, el mapa y el bosque. Ir al arco 442 activa el tema 114 durante el seguimiento. El guía permite pasar por la salida del fondo del claro 215 sin comprar el mapa y acciona el cartel del barranco. La partida conserva el tramo y el tiempo de espera.

El índice registra 941 de 1.152 bloques con lógica parcialmente implementados (81,7 %). Quedan 211 por revisar. Falta la conversación entre el tendero y Carla al llegar, además de contrastar los gestos de salida y la cadencia con DOS.

## 0.61.49 · Las mesas de la taberna

Cuatro grupos de comensales alternan entre dos posturas y otros cinco vuelven al reposo en el mismo turno. El fuego y los dos grupos de imágenes del fondo avanzan con cada paso. Si Guybrush ocupa el destino del cocinero, este elige otra vez entre los 29 objetos de servicio. Se conserva el desvío al guardar la partida.

El índice registra 938 de 1.152 bloques con lógica parcialmente implementados (81,4 %). Quedan 214 por revisar. La distancia al destino se mide sobre el mapa transitable y falta cotejarla con DOS.

## 0.61.48 · Las visiones de la tienda vudú

La esfera sube y baja con dos destellos azules por movimiento. El verde marca la aparición o la despedida de la vidente. Si Guybrush ya pasó las tres pruebas en la primera consulta, la segunda profecía continúa sin una nueva aparición. Escape restaura la paleta de la tienda.

El índice registra 936 de 1.152 bloques con lógica parcialmente implementados (81,25 %). Quedan 216 por revisar. Falta comparar la duración con la versión DOS y recuperar los distintos puntos de interrupción de la conversación.

## 0.61.47 · Órdenes desde los postes

Guybrush conserva el destino o la acción al bajar de cualquiera de los postes de la costa. Es posible pulsar directamente en la casa desde el extremo lejano del cable. La subida recupera los dos sonidos por tramo del traje 35. El guardado distingue las dos orillas y permite retomar la partida sobre el poste.

El índice registra 933 de 1.152 bloques con lógica parcialmente implementados (81,0 %). Quedan 219 por revisar. El cambio de paleta de LS 200 depende del modo de vídeo 14 y sigue pendiente.

## 0.61.46 · La jaula de Meathook y el túnel

La revelación del ave activa doce verbos con sus atajos de teclado. El panel habitual vuelve al comenzar el reclutamiento o la retirada. El túnel de la derecha y el retroceso hacia la izquierda dan lugar a la conversación de despedida. Meathook recuerda la huida si llegó a acusar a Guybrush de cobarde.

El índice registra 932 de 1.152 bloques con lógica parcialmente implementados (80,9 %). Quedan 220 por revisar. El [contraste de la casa](research/meathook.md) recoge los verbos y las condiciones de salida.

## 0.61.45 · La salida de Otis

La fuga distingue **Dar** de **Usar** y conserva el ofrecimiento de una jarra vacía. Ambas celdas consumen el recipiente al comenzar el vertido. La puerta de Otis se abre para dejarlo salir y vuelve a mostrar la cerradura corroída después del cierre. La promesa de embarcar determina los recorridos y la despedida.

La cobertura permanece en 928 de 1.152 bloques con lógica parcialmente implementados. Este cambio profundiza en dos guiones que ya figuraban en el índice. El [contraste de la cárcel](research/carcel.md) detalla las condiciones, las esperas y los sonidos. Falta comparar la sincronización con el original.

## 0.61.44 · La celda vecina

La rata cambia de rumbo y se detiene entre paseos. El repelente interrumpe el paseo durante esa visita y se puede entregar después a Otis. El grog activa el vertido con el traje 47, la corrosión, los sonidos de la puerta, el recorrido de la rata y las réplicas de Otis si sigue preso. Al volver, la celda permanece cerrada con la cerradura soldada.

El índice registra 928 de 1.152 bloques con lógica parcialmente implementados (80,6 %). Quedan 224 por revisar. Las duraciones se han trasladado a ciclos del motor y falta medir la sincronización en DOS.

## 0.61.43 · Fester en la cárcel

Otis puede revelar sus sospechas sobre Fester. El sheriff entra mientras Otis termina de hablar, se acerca a Guybrush, responde a una de cuatro frases y se marcha por la puerta. La despedida anticipada conserva la presentación posterior de Otis. El guardado recuerda si Guybrush agotó el tema y si Fester llegó a intervenir.

El índice registra 927 de 1.152 bloques con lógica parcialmente implementados (80,5 %). Quedan 225 por revisar. El [contraste de la cárcel](research/carcel.md) documenta las ramas y los puntos de movimiento.

## 0.61.42 · Pasos entre niveles del astillero

Ya se puede subir a la zona alta y volver al muelle. El personaje se acerca al paso y espera seis ciclos antes de cruzar. Durante esa pausa se bloquean las órdenes y el guardado.

El índice registra 926 de 1.152 bloques con lógica parcialmente implementados (80,4 %). Quedan 226 por revisar. Falta comparar con DOS qué objeto recibe el clic cuando el barco y los accesos se superponen.

## 0.61.41 · Máquina de grog y banderines del astillero

La máquina admite los doblones del inventario. Cada uso con dinero descuenta una unidad. Empujar o tirar activa la secuencia de tres ruidos sin cobrar. Abrir, encender, apagar y usar sin monedas tienen respuestas distintas. Los banderines cambian en seis intervalos de cámara.

El índice registra 922 de 1152 bloques con lógica parcialmente implementados. Quedan 230 por revisar. Falta contrastar el gesto entre las dos frases finales y la velocidad de los banderines.

## 0.61.40 · La cuerda y el contador de aire

La [cuerda](research/aire.md) tiene en cuenta el destino y el sentido de marcha. Cuando el protagonista se queda sin aire, cambia su paleta, flota y aparecen los seis verbos especiales. El aviso del libro de pistas dura un segundo. Para los objetos se usa la coordenada de aproximación que figura en su ficha. Queda cotejar esa interpretación en ejecución.

El índice registra 921 de 1152 bloques con lógica parcialmente implementados. Quedan 231 por revisar.

## 0.61.39 · Conversación sobre el muelle

Tras 90 segundos bajo el agua aparecen dos paseantes. Sus doce intervenciones se reparten en quince páginas. El jugador puede seguir usando los verbos durante la conversación. Si recoge el ídolo, se cancela la espera o se interrumpe la charla. La despedida y la dirección de salida dependen de si los personajes habían llegado al centro del muelle y de cuánto habían avanzado.

El índice registra 920 de 1152 bloques con lógica parcialmente implementados. Quedan 232 por revisar. La duración de cada página y la selección del vestuario usan las reglas del motor propio y queda comparar su sincronización con el original.

## 0.61.38 · Animación bajo el muelle

Se han conectado los cinco fotogramas de la superficie, las algas, dos peces con rutas independientes y un banco que cambia de sentido, altura y composición entre cruces. La escena usa la variante de mayor velocidad de máquina de la sala 42. Las animaciones avanzan durante los diálogos. Las rutas usan un generador propio y la cadencia de giro es aproximada.

El índice registra 917 de 1152 bloques con lógica parcialmente implementados. Quedan 235 por revisar. Sigue pendiente la conversación ambiental del muelle.

## 0.61.37 · Música de la reunión y de la promesa

El [tema del muelle](research/muelle.md) empieza con el diálogo tras salir del agua. La introducción 117 da paso al bucle 118. Si el ídolo completa las pruebas, saltar la promesa inicia directamente el bucle. La música continúa en la panorámica y se detiene al salir de la sala 33.

La partida recuerda qué partitura está activa y la reproduce desde el principio al cargar. En la promesa, la entrada musical coincide con la primera frase en lugar de comenzar durante la aproximación. Se mantienen los 914 bloques con cobertura parcial.

## 0.61.36 · Regreso al muelle y embarque desde el arco

Con las tres pruebas superadas, el barco comprado y los tres compañeros reclutados, el arco de la calle baja permite embarcar igual que la escalera del mirador y el acceso del mapa. Antes se descartaba la compra del barco al llegar desde la calle baja.

Al salir del [primer plano del muelle](research/muelle.md) por cualquiera de los extremos, la cámara conserva el encuadre hasta salir de la franja de entrada. El guardado recuerda el lado y acepta partidas anteriores sin esa información.

El índice registra 914 de 1152 bloques con lógica parcialmente implementados. Quedan 238 por revisar, entre ellos el tránsito ambiental del muelle. Falta comparar la cadencia del desplazamiento con el original.

## 0.61.35 · Salida por la ventana

Al terminar la búsqueda del ídolo, incluso si se pulsa Esc, se ve y se oye [la rotura de la ventana](research/despacho.md). El jugador puede omitir el resto de la caída con otro Esc. El protagonista conserva el ídolo, pierde la lima y pronuncia sus tres frases antes de que aparezca el sheriff.

El índice registra 29 efectos en 22 bloques de diez salas. Continúan los 912 bloques parciales. La duración de cada pausa de animación es aproximada y el aterrizaje se ajusta al punto transitable más cercano, un píxel por debajo de la posición del guion.

## 0.61.34 · Cámara y sonidos de la mansión

El vestíbulo mueve cinco elementos del primer plano con la cámara. Los dos robos comparten los [ruidos y las marcas animadas](research/despacho.md) durante nueve desplazamientos. Al buscar el jarrón, las marcas se ocultan y el sonido sigue. El botón rojo sacude la imagen. Saltar cualquiera de las dos secuencias corta los efectos.

El índice registra 912 de 1152 bloques con lógica parcialmente implementados. Quedan 240 por revisar. Se han identificado 29 efectos en 21 bloques de diez salas. Queda comparar la cadencia y añadir la marca y el sonido al romperse la ventana en el segundo robo.

## 0.61.33 · Los Hombres de Baja Moral

Ya se puede [hablar con el grupo de la calle baja](research/piratas.md), preguntar por el mapa y negociar las actas por dos doblones. El comportamiento de la rata y las respuestas de los piratas cambian con las visitas. El juego conserva la conversación, el documento y los avisos al guardar.

El índice alcanza 905 de 1152 bloques con lógica parcialmente implementados. Quedan 247 con lógica por revisar. Falta comparar la cadencia de las voces y gestos con el original y admitir el orden inverso para usar las actas con el manual.

## 0.61.32 · Nombres de los alimentos y aviso de la calle baja

El nombre de cada ración depende de la última acción realizada. Al [condimentar el pescado](research/estofado.md) directamente cambia el nombre. Al sacarlo de una olla picante recibe la clase que indica el guion. El guardado distingue los dos casos. Empujar o tirar de la olla muestra el aviso de que está hirviendo.

El [ciudadano de la calle baja](research/transeuntes.md) emite un aviso breve cuando la cámara se detiene cerca de él. En la calle alta, pulsar en los caniches también lleva al jardín. El índice alcanza 899 de 1152 bloques con lógica parcialmente implementados. Quedan 253 con lógica por revisar.

## 0.61.31 · La llegada de la gaviota y el cocido picante

La [gaviota](research/gaviota.md) entra al cruzar la cocina por primera vez. Las visitas posteriores la encuentran posada si el pescado sigue allí. El tablón queda enganchado al recogerlo. El [pétalo en la olla](research/estofado.md) permite condimentar varias raciones consecutivas. Las marcas opcionales `GULL` y `SPICE` conservan la visita y la receta.

Hay 897 de 1152 bloques con lógica parcialmente implementados. Quedan 255 con lógica por revisar. Falta comparar la cadencia con el original y distinguir las dos formas de condimentar el pescado.

## 0.61.30 · La cocina y los vuelos de la gaviota

El ambiente de la cocina se interrumpe al llenar un recipiente y se reanuda al terminar. La [gaviota](research/gaviota.md) sigue cinco recorridos, con aleteos al cambiar de tramo. A partir del quinto salto alterna los tres vuelos largos. Al llevarte el pescado, el ave termina su vuelo, lo busca y sale por la derecha.

La revisión incorpora cuatro bloques más y alcanza 895 de 1152 bloques con lógica (77,7 % de cobertura parcial). Quedan 257 con lógica por revisar. Los otros 497 de los 1649 bloques del inventario están vacíos o solo contienen una orden de fin. Las cifras no miden cuánto juego está acabado.

## 0.61.29 · El jarrón y el barril

El [jarrón del vestíbulo](research/jarron.md) se puede usar en el barril de la cocina. El grog lo destruye y el protagonista comenta el resultado. La partida conserva la pérdida y el despacho omite la búsqueda del jarrón si ya se rompió. Las jarras y el jarrón comparten el sonido 48 y un segundo de vertido. El tiempo de deterioro de una jarra comienza después.

Se amplían bloques ya revisados. El índice sigue en 891 de 1649 bloques parciales. Queda contrastar la pose de salida y la pausa del sonido ambiental con el original.

## 0.61.28 · Las noticias del bar

El [cocinero](research/cocinero.md) responde a las tres preguntas iniciales y aconseja cómo buscar a la gobernadora. Preguntarle por los piratas cambia la siguiente visita al arco. El menú recuerda los asuntos tratados, la bebida y la despedida al guardar y cargar. Falta comparar la duración de las pausas y los gestos con el original.

SC 59 ya figuraba como parcial. Su ampliación mantiene el recuento en 891 de 1649 bloques con revisión parcial.

## 0.61.27 · El arco y las reservas

El [arco de la calle alta](research/arco.md) conecta el pueblo y el jardín con un desplazamiento de cámara en ambos sentidos. Tras completar las tres pruebas, el encargado pregunta si tienes reserva. Al guardar y volver, recuerda qué le preguntaste y si ya reservaste.

La revisión de OC 444 y LS 204 sitúa el índice en 891 de 1649 bloques parciales. De los 758 pendientes, 261 contienen lógica, 466 están vacíos y 31 solo indican el final. Falta enlazar una respuesta del cocinero con la conversación del arco y comparar los tiempos con el original.

## 0.61.26 · De la tienda a la iglesia

En la [calle alta](research/transeuntes.md#trayectos-de-la-calle-alta), los transeúntes eligen entre seis puntos y evitan el callejón mientras Guybrush aún no conoce a quien lo llama. El guardado reconstruye los recorridos de ambas calles. Queda reproducir la transición de cámara desde el jardín, que se aproxima por la posición del protagonista.

La revisión de EN, EX y LS 200 de la sala 34 eleva el índice a 889 de 1649 bloques parciales. De los 760 pendientes, 263 contienen lógica, 466 están vacíos y 31 solo indican el final.

## 0.61.25 · Transeúntes en la calle baja

La sala 35 tiene [peatones con rutas y vestuario variables](research/transeuntes.md). El sistema de animación permite usar distintos grupos de acciones y paletas del mismo traje. La partida conserva el recorrido sin depender de un guardado original. En la calle alta aún falta integrar el tránsito.

Ocho bloques nuevos elevan el índice a 886 de 1649 bloques parciales. De los 763 pendientes, 266 tienen lógica, 466 están vacíos y 31 solo indican el final.

## 0.61.24 · Cartel electoral del muelle

El [cartel](research/cartel.md) cambia con las conversaciones de la taberna, el nombre de LeChuck, la prueba del ídolo y las noticias del secuestro. El guion editable del muelle contiene las cinco respuestas. La partida conserva la noticia incluso si el jugador aún no tiene la carta.

La auditoría de la velocidad en el muelle añade LS 202 y EX como parciales. Hay 878 de 1649 bloques parciales. Quedan 771 por revisar, de los que 274 contienen lógica, 466 están vacíos y 31 solo indican el final.

## 0.61.23 · Del mirador al muelle

[Esc durante la presentación](research/presentacion.md) lleva al título de la primera parte y otro Esc permite pasar al muelle. Para explorar el mirador desde la presentación usa **V**. La entrada elimina una espera adicional antes de acercarse al vigía y respeta dos pasos de espera al girarse el personaje.

La revisión del título incorpora EN y LS 200 de la sala 96 al índice de implementaciones parciales. Hay 876 de 1649 bloques parciales. Entre los 773 pendientes quedan 276 con lógica, 466 vacíos y 31 que solo indican el final. Falta comparar la sincronización de la música con el original.

## 0.61.22 · Regreso al mirador

El [vigía](research/vigia.md) desaparece al completar las tres pruebas y vuelve tras la escena del muelle. Hablar con él abre la conversación sobre la gobernadora. La siguiente visita conserva la respuesta aunque se guarde y se cargue la partida. El motor usa la entrega de la carta para distinguir las visitas jugables. El original cambia el estado antes, durante la cinemática.

La revisión del objeto 497 identifica como parcial la lógica de los doblones que ya estaba en el motor. El índice registra 874 de 1649 bloques con implementación parcial. De los 775 pendientes, 278 tienen lógica, 466 están vacíos y 31 solo indican el final.

## 0.61.21 · Variantes del laberinto

En [Capas](editor/README.md#laberinto) se pueden duplicar piezas y cambiar su grupo. Las 18 originales mantienen sus identificadores y sus 30 parejas. El motor y el lector de partidas admiten las nuevas piezas de ambos lados.

En una copia temporal, Chromium creó dos piezas y modificó sus grupos. El motor sorteó ambas, recuperó una partida con la pareja nueva y rechazó los lados invertidos. Las 2440 filas de zonas y rutas de las 40 combinaciones coincidieron con el editor. Esta ampliación del editor no añade bloques de guion a la cobertura.

## 0.61.20 · Siete vistas desde la terraza

La [escultura de la terraza](docs/motor.md#cambiar-de-vista) se puede empujar y tirar desde ambos lados. La posición determina qué se ve con el catalejo en la terraza y en la cumbre. Se conservan el ángulo y el último sentido de giro al guardar. La variante de los restos del barco sigue pendiente.

El índice registra 873 bloques con implementación parcial de 1649. De los 776 pendientes, 279 contienen lógica, 466 no contienen instrucciones y 31 solo indican el final.

## 0.61.19 · El catalejo del fuerte

El [catalejo](research/catalejo.md) se puede examinar, recoger y abrir. Si se abre en el suelo, la lente queda allí hasta que la recojas. Las partidas conservan la forma y la ubicación del objeto. Con el catalejo intacto, Mirar y Usar en la terraza y la cumbre activan la escena de observación. En ambas salas se muestra la vista inicial del barco. Queda conectar los demás ángulos y el estado del barco hundido. Todavía falta la interacción de la lente en el río.

El editor permite ajustar el objeto 843. En el menú de depuración puedes añadir el catalejo en el fuerte, la terraza y la cumbre. El índice de guiones recoge 872 correspondencias parciales de 1649 bloques. Quedan 280 bloques con lógica por revisar, 466 sin instrucciones y 31 que solo terminan.

## 0.61.18 · Tripulación y cartel de la cubierta fantasma

En la cubierta del barco puedes examinar a la [tripulación](research/motin.md) o hablar con ella. Los temas disponibles dependen de la conversación anterior, del papel del camarote y de si ya se ha avistado la isla. El guardado de exploración conserva las respuestas vistas. En la cubierta fantasma puedes leer las dos páginas del cartel con Mirar o el botón derecho.

El editor permite ajustar ambas zonas de interacción. El inventario de guiones recoge 870 correspondencias parciales de 1649 bloques. Quedan 282 bloques con lógica por revisar, 466 sin instrucciones y 31 que solo terminan.

## 0.61.17 · Animación de cocina y vapor de la receta

El [fuego y la olla](research/cocina-barco.md) mantienen un ciclo propio al caminar. El vapor de la receta usa cuatro paletas breves y recupera los colores de la cocina en el quinto paso. Para omitir los destellos, usa `--reduce-flashes` en la versión nativa o activa la preferencia de movimiento reducido antes de abrir la web.

Las pruebas contrastan cada índice de color en C++, las parejas de imágenes en Chromium y los dos modos de la receta con los ocho ingredientes. Se actualizó el informe de sonidos con el efecto 22 de la búsqueda en el laberinto. El índice de guiones recoge 867 correspondencias parciales de 1649 bloques. Quedan 285 bloques con lógica por revisar, 466 sin instrucciones y 31 que solo terminan.

## 0.61.16 · Cuerda de la bodega

La [cuerda](research/bodega.md#cuerda-y-condición-de-entrada) se puede examinar y recoger. Aparece en la última página del inventario del barco y se puede añadir con el grupo de la cacerola en el menú de depuración. El editor de salas permite ajustar su zona y su punto de llegada. Falta la rama «Usar».

En Windows se comprobó la descripción antes y después de recogerla y la carga de partidas con y sin el objeto. En Chromium se compararon los 32 × 24 píxeles del suelo con la imagen extraída y se verificaron las tres fases de la animación. El inventario de guiones recoge 865 correspondencias parciales de 1649 bloques. Quedan 287 bloques con lógica por revisar, 466 sin instrucciones y 31 que solo terminan.

## 0.61.15 · Objetos interactivos en salas nuevas

El [editor](editor/README.md#crear-un-objeto-interactivo) permite dibujar, nombrar y eliminar zonas interactivas en salas propias. Se puede asignar una salida y decidir si se activa al pulsar o después de caminar. El fondo se conserva.

En una copia temporal se creó un pasadizo sobre una zona existente, se eliminó junto con su enlace y se volvió a crear. Tras renombrarlo y recargar, las pruebas en C++ y WebAssembly comprobaron su prioridad y la salida inmediata. Se verificaron la protección de la entrada, la conservación de la plantilla y las 13 pruebas de Windows.

## 0.61.14 · Salidas entre salas nuevas

El [editor de salas](editor/README.md#conectar-dos-salas-nuevas) permite elegir una sala de destino para cada objeto. El visor F7 sigue el enlace al llegar a la zona de interacción. La entrada de la otra sala determina la posición y la orientación del personaje. Las conexiones son independientes de la historia.

En una copia temporal se guardaron, eliminaron y restauraron enlaces de ida y vuelta. El servidor rechazó destinos inválidos sin modificar el JSON. Las pruebas nativas comprobaron la interrupción del recorrido y el viaje de ida y vuelta. Chromium verificó el cambio mediante pulsaciones táctiles y la conservación del guardado.

## 0.61.13 · Creación y prueba de salas

El [editor](editor/README.md#crear-y-probar-una-sala) permite crear salas a partir de una plantilla y probarlas con F7 después de compilar. El visor funciona al margen de la historia.

En Chromium se crearon y reabrieron dos salas temporales. Las pruebas de C++ y WebAssembly comprobaron el movimiento y el cambio de sala. En el navegador también se verificaron los controles táctiles, la salida con Esc y la conservación de la partida guardada. Las salas de prueba quedan fuera de los paquetes normales.

## 0.61.12 · Creación de zonas transitables

En [Caminos](editor/README.md#modificar-caminos-en-una-sala) se pueden dibujar zonas de cuatro vértices en 31 salas. La zona hereda profundidad y escala de la seleccionada. Los índices anteriores permanecen intactos. Las piezas dinámicas del laberinto quedan fuera de esta edición.

En Chromium se creó, conectó, ajustó y guardó una sexta zona del mirador sobre una copia. Tras recompilar los recursos, C++ comprobó la ruta de ida y vuelta. El editor y C++ coincidieron en 5760 rutas de 32 salas con variantes de geometría y conexiones. Pasaron las pruebas del editor de salas y laberinto y las 13 pruebas de Windows. Se generaron los paquetes locales de Windows y web.

## 0.61.11 · Conexiones de movimiento

El [editor de salas](editor/README.md#modificar-caminos-en-una-sala) permite abrir y cerrar pasos bidireccionales entre zonas contiguas, previsualizar el recorrido y guardar la tabla que se compila en C++. Se aplica a 30 salas. El mástil solo tiene una zona y el laberinto usa la combinación de piezas.

Se compararon 3900 rutas de 32 salas con el motor C++ en Windows, incluidas variantes modificadas. En Chromium se cerró y volvió a abrir un paso del mirador sobre una copia. Pasaron las pruebas del editor de caminos, salas y laberinto y las 13 pruebas de Windows. Se generaron los paquetes locales de Windows y web.

## 0.61.10 · Saltos durante la entrega

Esc avanza por separado la oferta, el primer plano y las indicaciones. Guybrush se acerca y levanta la cabeza aunque se omita el primer diálogo. El grupo termina de retirarse antes de que aparezca la cabeza en el inventario. La pausa del collar comienza al finalizar la explicación. [Contraste de los tres tramos](research/favor-aldea.md#saltos-por-tramos-en-06110).

Pasaron las 13 pruebas de Windows, la comprobación de los tres destinos de salto del guion y los recorridos de favor y laberinto en Chromium. Se generaron los paquetes locales de Windows y web. Queda comparar fundidos, poses y velocidades con el original.

## 0.61.9 · Entrega del navegante

La entrega del folleto reproduce el primer plano, la mirada, las instrucciones y la pista adicional sobre la entrada para quien aún la desconoce. El inventario recibe la cabeza al terminar. La visita al pasillo queda registrada aunque se vuelva antes de ver las setas. [Condiciones, guardados y diferencias respecto al original](research/favor-aldea.md#entrega-del-navegante-en-0619).

Pasaron las 13 pruebas de Windows y los recorridos de favor y laberinto en Chromium. Se contrastaron las 21 páginas de la entrega. Las pruebas nativas cubren las dos longitudes del diálogo y el salto desde el primer plano. Se generaron los paquetes locales de Windows y web. La cobertura sigue en 864 bloques con correspondencia parcial de 1649.

## 0.61.8 · Despedida y regreso al poblado

Al rechazar el favor, los tres habitantes se retiran y la conversación se reabre al regresar desde el norte. Las preguntas consumidas permanecen en la partida. Si existe la promesa, el grupo espera el folleto y alterna gestos. [Guiones y límites de la animación](research/favor-aldea.md#entrada-y-despedida-en-0618).

Pasaron las 13 pruebas de Windows, la comparación de 105 páginas de diálogo y las comprobaciones de posiciones y condiciones de los guiones. En Chromium se probaron el intercambio con Herman, la despedida y el regreso, además de la ruta del favor hasta la entrega del folleto. Los recorridos parten de accesos de depuración. Se generaron los paquetes locales de Windows y web.

## 0.61.7 · El reloj y el cruce

Mirar el reloj interrumpe el paseo. En el cruce, las órdenes sobre el cable distinguen el punto pulsado, la acción sin objeto y el uso del pollo con polea. La fachada permite abrir, cerrar y entrar por la puerta. El libro vudu del editor contiene nueve respuestas nuevas con los fondos de calle y cruce. [Guiones y límites](research/distancia.md#sala-48).

Pasaron las 13 pruebas de Windows y las pruebas de Chromium del editor y del recorrido de Meathook. Se generaron los paquetes locales de Windows y web. Hay 153 coincidencias de texto entre las 239 respuestas literales indexadas. La correspondencia parcial sigue en 864 de 1649 bloques.

## 0.61.6 · Pasos del laberinto

Ir a sigue el cursor en las dos zonas de paso y Mirar conserva la posición. La cámara acompaña el cruce al superar el umbral. La guía descarta el paso inferior inexistente en la combinación de piezas 9 y 17. [Análisis de los pasos y límites pendientes](research/laberinto.md#pasos-entre-mitades).

Pasaron las 13 pruebas de Windows, incluidos 48 recorridos del laberinto. La prueba táctil de Chromium comprobó Mirar, el cruce, la carga, el collar y la huida. Se generaron los paquetes locales de Windows y web. La correspondencia parcial sigue en 864 de 1649 bloques.

## 0.61.5 · Cruce de la cortina

Ir a sobre el suelo al pie de la cortina de la taberna permite cruzar en ambas direcciones. El [análisis de distancia](research/distancia.md) identifica los once objetos con clase 8 inicial. El índice registra 864 bloques con correspondencia parcial y 785 pendientes, de los que 288 contienen lógica por revisar.

Pasaron las 13 pruebas de Windows x64 y la prueba de la taberna en Chromium. La partida guardada registró (330, 137) a la derecha y (310, 135) a la izquierda tras ajustar el destino al suelo transitable. Se generaron paquetes locales de Windows y web.

## 0.61.4 · Interacciones a distancia

El cuadro de la habitación del capitán se puede examinar sin que Guybrush camine hacia la alarma. El sol del río admite Mirar e Ir a. La partida conserva el recuerdo de la interacción y puede cargar registros sin esa marca. El editor permite cambiar la opción en ambos objetos y editar las dos zonas adicionales de la bodega. Hay 177 zonas en 32 salas. [Análisis de SC 2, OC 194 y OC 301](research/distancia.md).

Pasaron las 13 pruebas nativas en cada plataforma, Windows x64 y Linux x86_64. En Chromium se comprobaron las dos respuestas a distancia y el cambio en el comentario de entrada al río. También se probaron el editor de salas, la ruta de la llave, la charca y la cumbre. Los cuatro archivos web coinciden con la compilación aislada. Tras esa compilación solo se amplió la prueba de distancia en el ZIP de fuentes. Se verificaron los paquetes y el servidor local.

El índice llega a 863 bloques con correspondencia parcial. De los 786 restantes, 289 contienen lógica por revisar. El resto son 466 registros de objeto sin instrucciones locales y 31 bloques con solo la instrucción final.

## 0.61.3 · Bodega del barco

El jugador puede abrir y examinar los barriles vacíos y el segundo grupo de baúles oxidados. El vino tiene tres respuestas editables. Mirar conserva la pausa entre sus dos páginas. La bodega alterna seis imágenes en dos zonas y elige entre tres efectos ambientales. La temporización sigue pendiente de comparación. [Referencias y límites](research/bodega.md).

Pasaron las 13 pruebas de Windows y las 13 de Linux, además de la verificación de los paquetes y del servidor local. Las pruebas de Chromium verificaron las tres parejas sincronizadas, el recorrido del viaje y la presencia de sonido ambiental sin música, que se silencia al abrir F8. La web generada desde el ZIP de fuentes coincide en los cuatro archivos con la local. Después se amplió la prueba de audio y se comprobó que era el único archivo diferente del ZIP final.

El índice registra 860 bloques parciales y 789 sin revisar. Hay 292 con lógica pendiente de revisión, 466 registros de objeto sin instrucciones locales y 31 bloques con solo la instrucción final. El [índice de respuestas](research/respuestas.csv) identifica 239 entradas simples por objeto y verbo. De ellas 150 coinciden en texto y división de páginas con al menos una clave editable. No implica que las 150 rutas se ejecuten correctamente.

## 0.61.2 · Oclusión de objetos

Las 532 imágenes de objetos distintas que procesa el compilador incluyen 396 con un plano, 70 con dos y 66 en salas sin máscara. Los 536 planos asociados se componen al dibujar la imagen. Se eliminó el repintado aproximado del baúl del camarote. El [análisis de la rutina original](research/planos-vga.md) documenta la escritura por reemplazo y los cinco PNG con 80 píxeles inferidos en total. Los JSON parciales siguen conservando los huecos originales.

La prueba de depuración contrasta los planos del baúl cerrado y abierto, la bodega y el fuerte. En Chromium pasaron `viaje`, `laberinto`, `astillero`, `taberna`, `atlas` y `bosque`. Los recorridos no confirman por sí mismos los bits inferidos. Pasaron las 13 pruebas nativas tanto en Windows como en Linux. La web recompilada desde el paquete de 2.115 archivos coincide byte a byte con los cuatro archivos del paquete web local. Se comprobaron los paquetes y el servidor con `tests/distribucion.py --servidor --compilacion`. El índice de lógica conserva 856 de 1.649 bloques con correspondencia parcial.

## 0.61.1 · Máscaras del laberinto

El personaje se oculta tras las piezas de la sala 39 según su posición en cada combinación. La prueba nativa de depuración contrasta 30 composiciones de 640 × 144 con las huellas derivadas de los recursos y comprueba el cruce de cámara. El recorrido en Chromium pasó por el laberinto, el cambio de mitad y la carga. Windows x64 y Linux x86_64 superaron las 13 pruebas nativas en cada plataforma. La compilación web aislada desde el ZIP de fuentes produjo cuatro archivos idénticos a los de la compilación local. Se validaron los cuatro paquetes con `python tests/distribucion.py --servidor --compilacion`. Falta comparar la escena con una captura de la ejecución original.

## 0.61.0 · Profundidad y comprobación gráfica

Se compilan los dos planos en las seis salas con doble máscara. Se verificaron 81 fondos, 606 imágenes de objetos, 83 paletas y 63 máscaras de sala contra los bloques extraídos. Se recuperaron 593 máscaras completas de objetos. Quedan 80 píxeles indeterminados en cinco máscaras adicionales. [Informe](research/planos-vga.md).

Siguen registrados 856 bloques parciales. De los 793 sin revisar, 466 son registros de objeto sin instrucciones locales, 31 contienen solo una terminación y 296 tienen otras instrucciones. Estas cifras no miden el porcentaje de aventura jugable.

## 0.60.0 · Cabeza del navegante

El primer plano de Mirar conserva la conversación para Hablar. La primera indicación se comparte entre la entrada al laberinto y el uso de la cabeza dentro. Se guardan también la primera búsqueda sin resultado y la espera del pasillo. El efecto 22 se ha enlazado a la búsqueda. [Alcance y limitaciones](research/collar.md#inspección-y-orientación-0600). Hay 856 bloques parciales y 793 sin revisar de un total de 1.649.

## 0.59.0 · Objetos del laberinto

Se incorporan quince objetos examinables en veintiuna posiciones y una secuencia de reacciones que se conserva al guardar. El editor identifica las capas interactivas y su destino. [Registro técnico](research/laberinto.md#detalles-examinables-0590). El índice suma 850 bloques parciales y 799 sin revisar de 1.649.

## 0.58.0 · Colores de las cuevas

Se han vinculado siete bloques más al código propio. Hay 834 bloques parcialmente reconstruidos y 815 sin revisar de un total de 1.649. Se verifican el umbral de cámara del pasillo, los ciclos, la restauración de la paleta y las dos salidas de la cueva 732. [Alcance de las pruebas](research/laberinto.md#colores-y-regreso).

## 0.57.0 · Laberinto editable

El editor compone 30 variantes con 18 piezas y permite mover 146 capas. Se comprobaron los 1.830 registros de navegación contra el motor C++ y el desplazamiento del destino de una puerta en una copia compilada. La cobertura de la lógica se mantiene en 827 bloques parciales y 822 pendientes.

## 0.56.0 · Caminos editables

[Salas](http://127.0.0.1:8139/salas) permite desplazar vértices de las 300 zonas de movimiento de 32 mapas base. Se conservan las conexiones, el tamaño de las tablas y los estados de bloqueo. La vista previa se contrastó con 1.920 rutas del motor. El cambio del mirador se verificó en una copia temporal. La cobertura de scripts se mantiene en 827 bloques parciales y 822 pendientes.

## 0.55.0 · Chozas del poblado

Seis zonas nuevas en la sala 25. Las cinco chozas bajas recuerdan las visitas y la elevada responde según lo que ya ha descubierto Guybrush. La puerta reforzada alterna sus dos imágenes. Mirar a Herman cuando espera el recogeplátanos muestra su descripción. [Evidencia](research/chozas.md). El editor permite ajustar 174 zonas de 32 salas. El inventario contabiliza 827 bloques parciales y 822 pendientes.

## 0.54.0 · Editor de ramas del poblado

[Editar y probar el favor](http://127.0.0.1:8139/ramas). Las 28 opciones, sus condiciones, los destinos, las marcas de memoria y el orden de las intervenciones se compilan desde game/dialogues/favor.json. El editor permite crear menús adicionales enlazados a esta conversación y probarlos en ambas variantes del barco. Los guiones del resto de la aventura conservan su lógica anterior. La cobertura se mantiene en 818 bloques parciales y 831 pendientes.

## 0.53.0 · Seguimiento del mono entre salas

El mono sigue brevemente al jugador después de recibir fruta y lo acompaña de forma continuada después de la quinta pieza. Guarda la posición y la espera al entrar en la explanada. [Evidencia y ruta de prueba](research/fruta-playa.md). La caída inicial de fruta sigue requiriendo depuración. Se amplía SC 43, que ya se contaba entre los 818 bloques parciales. Quedan 831 sin revisar.

## 0.52.0 · El favor del poblado

[Análisis y límites](research/favor-aldea.md). Siete menús permiten pedir ayuda, hablar del barco o del dinero, descubrir dónde está la raíz y preguntar por la cabeza de navegante. La conversación conserva los temas agotados al guardar. El intercambio requiere dar el segundo folleto. La cobertura registra 818 de 1.649 bloques parciales y 831 pendientes. No mide la proporción de aventura jugable.

## 0.51.0 · Primera visita a la iglesia

[Notas y límites](research/iglesia-temprana.md). La iglesia permite entrar, caminar, guardar, cargar y salir por cualquiera de los lados antes de la boda. Ambas visitas comparten velas y música. El editor incorpora la calle principal y la iglesia, con 168 zonas en 32 salas. El informe de scripts registra 814 de 1.649 bloques parcialmente implementados y 835 sin revisar.

## 0.50.0 · Callejón de Mêlée

La sala 32 conecta con la 34 por los objetos 433 y 441. [Detalle del encuentro, pruebas y límites](research/callejon.md). El informe registra 811 de 1.649 bloques parcialmente implementados y 838 sin revisar. Las 26 transiciones directas reconocidas por el analizador tienen al menos una implementación parcial. El análisis no cubre todas las conexiones condicionales.

## 0.49.0 · Regreso con Herman

[Web](dist/nativo/Isla-0.49.0-web-wasm32.zip) y [análisis](research/vuelta-melee.md). El regreso alternativo incluye el diálogo con o sin Bob, la llegada al muelle y la tripulación en la choza. La pérdida del barco se selecciona en depuración. Sigue pendiente conectar su causa en la aventura. Hay 805 de 1.649 bloques parcialmente implementados y 844 sin revisar.

## Editor de 0.48.0 · Composición de créditos

Se pueden arrastrar las líneas de cada tarjeta, cambiar su altura y color y ajustar su duración. Las pruebas tests/editor.py y tests/editor_salas.py verifican la restauración, el rechazo de valores inválidos, la edición en copias temporales y la presencia de los nuevos valores en recursos.hpp. La vista previa es estática. Se conserva el número de tarjetas y de líneas.

## Editor de 0.48.0 · Regreso y créditos

Hay 32 apartados de texto y 157 zonas de interacción en 29 salas. Se incorporan los objetos del astillero, la boda, el desenlace y las 16 tarjetas de créditos. El editor de salas incluye los plátanos caídos (278). Las pruebas de navegador modifican copias temporales y verifican los metadatos de las tarjetas. Sin cambios en la lógica jugable ni en el recuento de scripts.

## 0.48.0 · Fruta de la playa

[Web](dist/nativo/Isla-0.48.0-web-wasm32.zip) y [análisis de la recogida](research/fruta-playa.md). F8 → Isla → 3 → I → 6 → F8 activa la caída en la playa. Coger añade dos o tres piezas según la visita anterior. La caída automática durante la historia sigue pendiente. El registro incluye 803 de 1.649 bloques con implementación parcial y 846 sin revisar.

## 0.47.1 · Conversaciones de la aldea

El número del personaje se usaba por error como duración. Ahora cada intervención activa el personaje y el color correspondientes y dura según la longitud de la frase. La conversación de la fuga empieza al terminar el desplazamiento de cámara. La prueba nativa de depuración comprueba los nueve turnos de la primera visita y a Herman. [Evidencia y límites](research/aldea.md). La cobertura de bloques no cambia.

## Hito 47 · El desenlace

[Web](dist/nativo/Isla-0.47.0-web-wasm32.zip), [Windows](dist/nativo/Isla-0.47.0-Windows-x64.zip), [Linux](dist/nativo/x86_64/Isla-0.47.0-Linux-x86_64.tar.gz), [fuentes](dist/nativo/Isla-0.47.0-fuentes.zip) y [verificación](dist/nativo/Isla-0.47.0-verificacion.json).

- [Guía](docs/motor.md#el-desenlace) y [evidencias](research/desenlace.md). Tras la boda se puede recorrer el diálogo de LeChuck, la secuencia del mapa, el astillero y el epílogo hasta los créditos.
- F8 → Final añade seis destinos. Hay 84 puntos de prueba. Los diálogos se editan en game/dialogues/desenlace.json y los créditos en game/creditos.json.
- 802 de 1.649 bloques con implementación parcial (48,6 %). Quedan 847 sin revisar, incluidos 466 sin instrucciones locales. La ruta continua desde el comienzo sigue incompleta. Quedan variantes del desenlace, efectos y tiempos por contrastar.

## Hito 46 · La boda

[Web](dist/nativo/Isla-0.46.0-web-wasm32.zip), [Windows](dist/nativo/Isla-0.46.0-Windows-x64.zip), [Linux](dist/nativo/x86_64/Isla-0.46.0-Linux-x86_64.tar.gz), [fuentes](dist/nativo/Isla-0.46.0-fuentes.zip) y [verificación](dist/nativo/Isla-0.46.0-verificacion.json).

- [Guía](docs/motor.md#la-boda) y [evidencias](research/boda.md). Desde el muelle se puede atravesar el pueblo, interrumpir la ceremonia y hablar con LeChuck y Elaine. El tramo termina al salir Elaine.
- F8 → Boda añade seis destinos. Hay 78 puntos de prueba. Las calles conservan el estado de la cuarta parte al guardar.
- 782 de 1.649 bloques con implementación parcial (47,4 %). Quedan 867 sin revisar, incluidos 466 sin instrucciones locales. Faltan las réplicas posteriores, el desenlace, el viaje con Herman y validar la sincronización de las escenas.

## Hito 45 · Regreso a Mêlée

[Web](dist/nativo/Isla-0.45.0-web-wasm32.zip), [Windows](dist/nativo/Isla-0.45.0-Windows-x64.zip), [Linux](dist/nativo/x86_64/Isla-0.45.0-Linux-x86_64.tar.gz), [fuentes](dist/nativo/Isla-0.45.0-fuentes.zip) y [verificación](dist/nativo/Isla-0.45.0-verificacion.json).

- [Guía](docs/motor.md#regreso-a-mêlée) y [evidencias](research/vuelta-melee.md). El diálogo con Bob enlaza con la llegada de la tripulación, una conversación que el jugador puede interrumpir y el viaje de vuelta. El rótulo de la parte cuatro usa el tema 107. Se puede pasear y guardar en el muelle.
- F8 → Raíz → 6 permite probar el tramo. En la entrega de la raíz y la conversación del acantilado se corrigen la posición y duración de los subtítulos.
- 766 de 1.649 bloques con implementación parcial (46,5 %). Quedan 883 sin revisar, incluidos 466 sin instrucciones locales. Faltan la alternativa con Herman, las salidas del muelle y ajustar animaciones y tiempos de la tripulación.

## Hito 44 · La botella de seltz

[Web](dist/nativo/Isla-0.44.0-web-wasm32.zip), [Windows](dist/nativo/Isla-0.44.0-Windows-x64.zip), [Linux](dist/nativo/x86_64/Isla-0.44.0-Linux-x86_64.tar.gz), [fuentes](dist/nativo/Isla-0.44.0-fuentes.zip) y [verificación](dist/nativo/Isla-0.44.0-verificacion.json).

- [Guía](docs/motor.md#la-botella-de-seltz) y [evidencias](research/regreso-raiz.md). La salida de la cueva con la raíz lleva a la entrega, la conversación con el mono y el regreso al acantilado sin barco. El fantasma explica lo de la boda.
- F8 → Raíz añade seis puntos con su inventario. Hay 72 destinos y el editor permite cambiar 156 objetos en 29 salas.
- 762 de 1.649 bloques con implementación parcial (46,2 %). Quedan 887 sin revisar, incluidos 466 sin instrucciones locales. Quedan pendientes el viaje a Mêlée, la sincronización de las animaciones y la selección original de algunas réplicas.

## Hito 43 · La llave y la raíz vudú

[Web](dist/nativo/Isla-0.43.0-web-wasm32.zip), [Windows](dist/nativo/Isla-0.43.0-Windows-x64.zip), [Linux](dist/nativo/x86_64/Isla-0.43.0-Linux-x86_64.tar.gz), [fuentes](dist/nativo/Isla-0.43.0-fuentes.zip) y [verificación](dist/nativo/Isla-0.43.0-verificacion.json).

- [Guía](docs/motor.md#la-llave-y-la-raíz-vudú) y [evidencias](research/llave-fantasma.md). El camarote jugable se distingue de la cinemática. Se pueden conseguir la llave, la manteca, las herramientas y la raíz.
- F8 → Capitán añade seis puntos de partida con inventario. Hay 66 destinos y el editor permite cambiar 156 objetos en 29 salas.
- 755 de 1.649 bloques con implementación parcial (45,8 %). Quedan 894 sin revisar, incluidos 466 sin instrucciones locales. Falta continuar desde la salida del barco con la raíz y verificar los efectos y tiempos originales.

## Hito 42 · La pluma y la jarra

[Web](dist/nativo/Isla-0.42.0-web-wasm32.zip), [Windows](dist/nativo/Isla-0.42.0-Windows-x64.zip), [Linux](dist/nativo/x86_64/Isla-0.42.0-Linux-x86_64.tar.gz), [fuentes](dist/nativo/Isla-0.42.0-fuentes.zip) y [verificación](dist/nativo/Isla-0.42.0-verificacion.json).

- [Guía](docs/motor.md#la-pluma-y-la-jarra) y [evidencias](research/pluma.md). Las salas 73 y 75 conectan con la cubierta. La pluma permite conseguir la jarra de grog del fantasma dormido.
- F8 → Fantasmas añade seis puntos de partida con inventario. Hay 60 destinos y el editor permite cambiar 137 objetos en 26 salas.
- 723 de 1.649 bloques con implementación parcial (43,8 %). Quedan 926 sin revisar, incluidos 466 sin instrucciones locales. Falta conectar la llave de la escotilla, las herramientas y la raíz.

## Hito 41 · El barco fantasma

[Web](dist/nativo/Isla-0.41.0-web-wasm32.zip), [Windows](dist/nativo/Isla-0.41.0-Windows-x64.zip), [Linux](dist/nativo/x86_64/Isla-0.41.0-Linux-x86_64.tar.gz), [fuentes](dist/nativo/Isla-0.41.0-fuentes.zip) y [verificación](dist/nativo/Isla-0.41.0-verificacion.json).

- [Guía de la cubierta](docs/motor.md#la-cubierta-del-barco-fantasma). F8 → Lava → 6. Embarque, primera conversación y huida, segunda visita, efecto del collar, música, regreso por la cueva y guardado. [Evidencias](research/collar.md).
- El editor de salas permite ajustar 122 objetos en 24 salas. La vista de diálogos ya distingue el primer plano del navegante y la cubierta.
- 700 de 1.649 bloques con implementación parcial (42,4 %). Quedan 949 sin revisar, incluidos 466 sin instrucciones locales. Faltan las conexiones con los interiores del barco y la progresión completa.

## Hito 40 · El collar del navegante

[Web](dist/nativo/Isla-0.40.0-web-wasm32.zip), [Windows](dist/nativo/Isla-0.40.0-Windows-x64.zip), [Linux](dist/nativo/x86_64/Isla-0.40.0-Linux-x86_64.tar.gz), [fuentes](dist/nativo/Isla-0.40.0-fuentes.zip) y [verificación](dist/nativo/Isla-0.40.0-verificacion.json).

- F8 → Lava → 6. Conversación en primer plano, dos vías de negociación, reanudación, guardado y equipamiento. [Guía](docs/motor.md#el-collar-del-navegante) y [evidencias](research/collar.md).
- 682 de 1.649 bloques con implementación parcial (41,4 %). Quedan 967 sin revisar, incluidos 466 sin instrucciones locales. El aspecto de Guybrush al equipar el collar y el embarque siguen pendientes.

## Hito 39 · El laberinto de lava

[Web](dist/nativo/Isla-0.39.0-web-wasm32.zip), [Windows](dist/nativo/Isla-0.39.0-Windows-x64.zip), [Linux](dist/nativo/x86_64/Isla-0.39.0-Linux-x86_64.tar.gz), [fuentes](dist/nativo/Isla-0.39.0-fuentes.zip) y [verificación](dist/nativo/Isla-0.39.0-verificacion.json).

- El segundo folleto de Stan se puede entregar en el poblado para conseguir la cabeza del navegante. El pasillo lleva a las cuevas. Tras seis aciertos se llega al acantilado del barco fantasma.
- **F8 → Lava** añade seis destinos. El editor permite ajustar 115 objetos en 23 salas. Las variantes del laberinto se modifican en game/rooms/laberinto.json.
- [Guía](docs/motor.md#el-laberinto-de-lava) y [referencias](research/laberinto.md). 676 de 1.649 bloques con implementación parcial (41,0 %). Quedan 973 sin revisar, incluidos 466 sin instrucciones locales. Falta subir al barco fantasma.

## Hito 38 · La llave de Herman

[Web](dist/nativo/Isla-0.38.0-web-wasm32.zip), [Windows](dist/nativo/Isla-0.38.0-Windows-x64.zip), [Linux](dist/nativo/x86_64/Isla-0.38.0-Linux-x86_64.tar.gz), [fuentes](dist/nativo/Isla-0.38.0-fuentes.zip) y [verificación](dist/nativo/Isla-0.38.0-verificacion.json).

- Se puede devolver el recogeplátanos a Herman, recibir su llave, abrir la Cabeza de Mono, bajar al pasillo y volver a la explanada. El estado se conserva al guardar.
- **F8 → Llave** añade seis destinos. El editor permite ajustar 111 objetos en 21 salas. La salida de la cueva al laberinto está pendiente.
- [Guía](docs/motor.md#la-llave-de-herman) y [referencias](research/aldea.md). 646 de 1.649 bloques con implementación parcial (39,2 %). Quedan 1.003 sin revisar, incluidos 466 sin instrucciones locales.

## Hito 37 · La explanada y el mini-ídolo

[Web](dist/nativo/Isla-0.37.0-web-wasm32.zip), [Windows](dist/nativo/Isla-0.37.0-Windows-x64.zip), [Linux](dist/nativo/x86_64/Isla-0.37.0-Linux-x86_64.tar.gz), [fuentes](dist/nativo/Isla-0.37.0-fuentes.zip) y [verificación](dist/nativo/Isla-0.37.0-verificacion.json).

- Desde el mapa este se llega a los tótems y a la cabeza gigante. El mono puede imitar el gesto de tirar de la nariz. El paso abierto permite acercarse al mini-ídolo y cogerlo.
- **F8 → Ídolo** añade seis destinos. El editor permite ajustar 109 objetos en 20 salas.
- [Guía](docs/motor.md#la-explanada) y [referencias](research/aldea.md). 635 de 1.649 bloques con implementación parcial (38,5 %). Quedan 1.014 sin revisar, incluidos 466 sin instrucciones locales. Sigue pendiente obtener los dos últimos plátanos sin depuración.

## Hito 36 · La ofrenda del poblado

[Web](dist/nativo/Isla-0.36.0-web-wasm32.zip), [Windows](dist/nativo/Isla-0.36.0-Windows-x64.zip), [Linux](dist/nativo/x86_64/Isla-0.36.0-Linux-x86_64.tar.gz), [fuentes](dist/nativo/Isla-0.36.0-fuentes.zip) y [verificación](dist/nativo/Isla-0.36.0-verificacion.json).

- Elige **F8 → Aldea → 4**, añade el mini-ídolo con **I → 6 → F8** y selecciona la primera respuesta. Tras la petición puedes ofrecer objetos. La entrega del mini-ídolo desbloquea la choza y permite salir con el recogeplátanos.
- El inventario y las puertas se conservan al guardar. Las partidas anteriores a la ofrenda siguen siendo compatibles.
- [Evidencia y límites](research/aldea.md). Hay 600 de 1.649 bloques con implementación parcial (36,4 %). Quedan 1.049 sin revisar, incluidos 466 sin instrucciones locales. Sigue pendiente recoger el mini-ídolo en la sala 69.

## Hito 35 · El poblado y la fuga

[Web](dist/nativo/Isla-0.35.0-web-wasm32.zip), [Windows](dist/nativo/Isla-0.35.0-Windows-x64.zip), [Linux](dist/nativo/x86_64/Isla-0.35.0-Linux-x86_64.tar.gz), [fuentes](dist/nativo/Isla-0.35.0-fuentes.zip) y [verificación](dist/nativo/Isla-0.35.0-verificacion.json).

- Desde el mapa norte se puede entrar al poblado, coger dos plátanos, contestar a los habitantes y escapar de la choza. El guardado conserva la fruta, la calavera y la apertura del suelo.
- F8 incluye seis destinos de Aldea. El editor permite ajustar 15 objetos más entre las dos salas.
- [Reconstrucción del poblado](research/aldea.md). Hay 595 de 1.649 bloques con implementación parcial (36,1 %). Quedan 1.054 sin revisar, incluidos 466 sin instrucciones locales. El porcentaje mide cobertura parcial de bloques. El juego sigue sin poder completarse.

## Hito 34 · Los peldaños y la cima

[Web](dist/nativo/Isla-0.34.0-web-wasm32.zip), [Windows](dist/nativo/Isla-0.34.0-Windows-x64.zip), [Linux](dist/nativo/x86_64/Isla-0.34.0-Linux-x86_64.tar.gz), [fuentes](dist/nativo/Isla-0.34.0-fuentes.zip) y [verificación](dist/nativo/Isla-0.34.0-verificacion.json).

- Los peldaños del cauce suben a la terraza y a la cima. Se puede leer la primera nota de la terraza, examinar la escultura, caminar hasta el borde y regresar al cauce. Dos aves recorren la playa sur, el fuerte, el cauce y la cima.
- **F8 → Rutas** añade seis destinos con inventario de prueba. En el destino 4 camina a la derecha hasta el saliente. Tras el rebote, el borde queda cerrado y se conserva al cargar. La [comparación de la trayectoria](research/cumbre.md) verificó 245 pasos frente a los bucles recuperados. Sigue pendiente medir los tiempos reales en DOS.
- El editor de salas admite 69 objetos en 16 habitaciones. La prueba guarda un punto de llegada de los peldaños en una copia y comprueba su uso al generar C++. La prueba de diálogos detectó una recarga innecesaria del fondo al cambiar de frase. Se corrigió y las dos pruebas de editor pasaron.
- Pasaron las pruebas web de apertura, audio, viaje, depuración, fuerte, charca y [cima](tests/cumbre.py), además de las 13 pruebas de Windows y las 13 de Linux. Se verificaron el arranque en X11 sobre WSL, el contenido servido por HTTP y la reproducción byte a byte de la web desde el paquete de 1.463 archivos. macOS sigue sin verificar.
- Hay 569 bloques con correspondencia parcial y 1.080 sin revisar. Siguen pendientes los encuentros con Herman, los cambios posteriores de la terraza, el desencadenante jugable del agua y el acceso normal desde el barco, entre otras escenas.

## Hito 33 · El cauce y la charca

[Web](dist/nativo/Isla-0.33.0-web-wasm32.zip), [Windows](dist/nativo/Isla-0.33.0-Windows-x64.zip), [Linux](dist/nativo/x86_64/Isla-0.33.0-Linux-x86_64.tar.gz), [fuentes](dist/nativo/Isla-0.33.0-fuentes.zip) y [verificación](dist/nativo/Isla-0.33.0-verificacion.json).

- La [sala del cauce](docs/motor.md#el-cauce-y-la-charca) permite entrar desde el centro, recorrer el fondo panorámico, mirar la roca, obtener la nota y volver al mapa. La charca cambia de terreno, animaciones, zonas de interacción y objetos al volver el agua.
- En **F8 → Isla Mono → 4**, pulsa el borde de arriba y elige la charca al sureste. **I → 5 → F8** activa el agua en depuración. Para obtener la cuerda, usa Coger en el suelo. El desencadenante jugable sigue pendiente, igual que los peldaños y los encuentros con Herman.
- La [prueba de la charca](tests/charca.py) contrasta los fotogramas de la cascada y el suelo tras recoger la cuerda con los PNG extraídos. Pasaron también las pruebas web de apertura, mapa, depuración, música y viaje, los dos editores y las 13 pruebas de cada plataforma nativa comprobada (Windows y Linux). El ejecutable Linux arrancó en X11 sobre WSL. El ZIP de 1.461 archivos reprodujo la web byte a byte en un directorio aislado. Se comprobó el contenido servido por HTTP. macOS sigue sin verificar.
- [Comparación de guiones](research/cauce.md). La nueva herramienta de análisis encuentra 84 rutas indirectas entre 222 candidatos. Las rutas candidatas no suman cobertura. El registro recoge 553 bloques parciales y 1.096 sin revisar, incluidos 466 sin instrucciones.

## Hito 32 · Los cinco mapas de Isla Mono

[Web](dist/nativo/Isla-0.32.0-web-wasm32.zip), [Windows](dist/nativo/Isla-0.32.0-Windows-x64.zip), [Linux](dist/nativo/x86_64/Isla-0.32.0-Linux-x86_64.tar.gz), [fuentes](dist/nativo/Isla-0.32.0-fuentes.zip) y [verificación](dist/nativo/Isla-0.32.0-verificacion.json).

- [Atlas](game/rooms/archipielago.hpp) conecta los cinco mapas y las playas 130, 131 y 132. La barca se queda en el último amarre. El guardado distingue el sector actual y la posición del mono. El desplazamiento del mono entre regiones aún es aproximado.
- En **F8 → Isla Mono → 4** pulsa la esquina superior izquierda y luego el fuerte. Coge la cuerda entre las piedras. La segunda cuerda continúa fuera de alcance en la charca seca. **I → 4 → F8** añade las cuerdas que faltan durante la prueba.
- Las tres notas de las playas y la charca se asignan por orden de visita. El mensaje de la botella es independiente. Los memos pueden releerse desde el inventario.
- Las pruebas web de apertura, música, viaje, depuración y [recogida de la cuerda](tests/atlas.py) pasaron. Las 13 pruebas de Windows y las 13 de Linux pasaron. Se verificó el arranque en X11 sobre WSL y el contenido servido por HTTP. La prueba independiente de los 29 bordes pasó. El paquete de 1.459 archivos reprodujo los archivos de la web byte a byte sin originales DOS.
- [Comparación con los guiones](research/atlas.md). Hay 537 bloques con correspondencia parcial y 1.112 sin revisar. Quedan pendientes el acceso normal desde el barco, la restitución del agua, los encuentros con Herman, el pueblo y la explanada, entre otras escenas.

## Hito 31 · La grieta y los remos

[Web](dist/nativo/Isla-0.31.0-web-wasm32.zip), [Windows](dist/nativo/Isla-0.31.0-Windows-x64.zip), [Linux](dist/nativo/x86_64/Isla-0.31.0-Linux-x86_64.tar.gz), [fuentes](dist/nativo/Isla-0.31.0-fuentes.zip) y [verificación](dist/nativo/Isla-0.31.0-verificacion.json).

La primera prueba nativa de embarque comprobaba la posición antes de que terminara el diálogo. Se corrigió para esperar el cambio de estado con límite temporal. Pasaron las 13 pruebas de Windows y las 13 de Linux. El paquete Linux arrancó en X11 sobre WSL. El ZIP de fuentes con 1.457 archivos reprodujo la compilación web byte a byte en un directorio aislado.

- La [grieta](game/puzzles/grieta.hpp) se abre desde el mapa sur. El destino 24 de debug prepara las dos cuerdas. Pueden colocarse en cualquier orden de inventario. La rama permite bajar a la raíz y la raíz da acceso a los remos. El personaje puede regresar al mapa, volver a la playa, equipar la barca y remar por el sur.
- El guardado registra la colocación de cada cuerda, los remos, la navegación y el punto de regreso. Conserva la lectura de las partidas antiguas. Las partidas incompatibles con la altura del personaje se rechazan.
- [MapGrid](engine/navigation/grid.hpp) evita los rodeos por los extremos de las zonas transitables. La ruta de prueba de (149,136) al acceso proyectado de la grieta (151,98) necesita 133 pasos. Se separa la navegación del desplazamiento a pie. El seguimiento del mono ya empieza tras las esperas de 4, 3, 6, 21 y 1 pasos registradas en LS 203.
- Pasaron las pruebas web de apertura, audio, viaje y depuración, además del editor. La prueba web recoge los remos, guarda, reinicia, carga, sale de la grieta y comprueba el regreso a tierra. La prueba nativa adicional comprueba el rechazo sin cuerdas y el guardado en mitad de la grieta y en la barca.
- La [comparación de guiones](research/grieta.md) recoge los límites. Las cuerdas aún requieren depuración. Siguen pendientes los recorridos de obtención en las salas 40 y 80, los demás mapas y el acceso normal desde el barco. Hay 478 bloques parciales y 1.171 sin revisar.

## Hito 30 · El mono de la jungla

[Web](dist/nativo/Isla-0.30.0-web-wasm32.zip), [Windows](dist/nativo/Isla-0.30.0-Windows-x64.zip), [Linux](dist/nativo/x86_64/Isla-0.30.0-Linux-x86_64.tar.gz), [fuentes](dist/nativo/Isla-0.30.0-fuentes.zip) y [verificación](dist/nativo/Isla-0.30.0-verificacion.json).

Pasaron las 13 pruebas de Windows, las 13 de Linux y el arranque en X11 sobre WSL. El navegador completó las cinco entregas, la carga temporal y el regreso al mapa. Pasaron también apertura, audio, viaje y editor. El paquete de 1.455 archivos se recompiló para web en un directorio aislado y los archivos resultantes coinciden byte por byte con los publicados en el servidor local. La [comparación de guiones](research/mono.md) detalla las limitaciones.

- El [encuentro del claro](game/cinematics/mono.hpp) enlaza el mapa sur y la sala 21 en ambos sentidos. El mono se desplaza, cambia de postura y trepa. Recuerda cuántos plátanos ha comido. Después del quinto sigue al personaje en el mapa sur. El recorrido usa una trayectoria directa si cada paso es transitable y conserva la búsqueda de ruta para rodear obstáculos.
- La primera fruta se recoge en la playa. Las otras cuatro solo están disponibles en depuración. Para probar el encuentro usa **F8 → Isla Mono → 5**. Para añadir las otras cuatro pulsa **I → 3 → F8**. Hay 23 destinos en total.
- Se mantiene la lectura de los guardados anteriores de la isla. El guardado ampliado valida las cantidades y las posiciones. Recupera el estado del puzle y reinicia el movimiento del mono. El editor muestra las cinco respuestas sobre el fondo del claro.
- La [prueba nativa](tests/debug.cpp) recorre las entregas, el rechazo de otro objeto, la espera durante la subida, las dos salidas, el regreso al punto del mapa y el seguimiento. La temporización de la animación y los recorridos siguen pendientes de comparación con la ejecución original.
- La cobertura registra 463 bloques parciales y 1.186 sin revisar de 1.649. Aún faltan las demás fuentes de fruta, la continuidad entre mapas y el paso normal desde el barco.

## Hito 29 · Inventario por etapa

[Web](dist/nativo/Isla-0.29.0-web-wasm32.zip), [Windows](dist/nativo/Isla-0.29.0-Windows-x64.zip), [Linux](dist/nativo/x86_64/Isla-0.29.0-Linux-x86_64.tar.gz), [fuentes](dist/nativo/Isla-0.29.0-fuentes.zip) y [verificación](dist/nativo/Isla-0.29.0-verificacion.json).

- Tras un salto, **I** abre el [inventario de prueba](docs/motor.md#objetos-de-prueba). Las opciones de Mêlée, barco e isla cambian los estados reales. Los saltos posteriores a las pruebas suponen que Guybrush compró el mapa. Los saltos parten de un recorrido preparado, sin copiar las decisiones de una partida en curso. F9 devuelve la partida original.
- La playa muestra dos páginas de objetos. Permite consultar la brújula, tarjeta, camiseta, nota, folletos, diario y saldo. El inventario omite objetos retirados por SC 104 y conserva en el guardado el historial de la receta. Falta completar la revisión de todas las variantes de equipaje.
- Pasaron las 13 pruebas de Windows y las 13 de Linux, el arranque en X11 sobre WSL, la apertura web, el recorrido del viaje, las mediciones de audio y los saltos con teclado y pantalla táctil. Las pruebas de inventario cubren los tres grupos de objetos en C++ y en navegador comprueban la copia temporal, la recuperación del plátano y el acceso a la receta. El paquete de fuentes contiene 1.454 archivos.

## Hito 28 · Llegada a la playa

- [La llegada](game/cinematics/playa.hpp) incluye el título, las visitas del mono y de Herman, el despertar al hacer clic, la recogida del plátano, el aviso, la barca sin remos y la transición de ida y vuelta al mapa sur. **F8 → Isla Mono** ofrece cuatro destinos de prueba. El acceso normal desde cubierta queda pendiente. También faltan los otros destinos del mapa, el movimiento del mono por la jungla y las interacciones posteriores.
- El editor permite previsualizar y modificar [los diálogos](game/dialogues/playa.json). El título y el mapa usan las pistas 106 y 116. La prueba web mide la señal de ambas y el silencio en la playa. Se corrigió la imagen del plátano y se comprueba la arena después de recogerlo.
- [Cobertura](research/cobertura.csv) de 448 bloques con implementación parcial y 1.201 sin revisar de 1.649. Son cifras de trazabilidad. No miden la fracción terminada de la aventura.

## Hito 27 · Efectos y conexiones compartidas

[Web](dist/nativo/Isla-0.27.0-web-wasm32.zip), [Windows](dist/nativo/Isla-0.27.0-Windows-x64.zip), [Linux](dist/nativo/x86_64/Isla-0.27.0-Linux-x86_64.tar.gz), [fuentes](dist/nativo/Isla-0.27.0-fuentes.zip) y [control de paquetes](dist/nativo/Isla-0.27.0-verificacion.json).

- [El sintetizador de efectos](engine/audio/effects.hpp) usa grupos de tres voces, prioridades, operadores, cambios, bucles y dos modulaciones por cambio. Los 70 efectos producen señal. Hay [16 efectos conectados](research/sonidos.json) a acciones del juego. Entre ellas están las puertas, el armario, la caja fuerte, la campanilla, el paso por el cable, la jaula, las celdas, el cartel del bosque, el tablón de la cocina y la olla. La mezcla, el timbre y algunos instantes de disparo son aproximados.
- El [índice original de audio](research/indice_audio.py) permitió recuperar los dos efectos de puerta que faltaban en la extracción anterior y las 19 versiones alternativas [Roland](assets/music/roland). Las 109 entradas se han localizado. El juego reproduce las partituras AD. La variante RO se ha convertido a JSON y MIDI para análisis y edición.
- El [catálogo](research/objetos.json) cruza los 939 objetos con sus salas. Se identificaron 117 llamadas compartidas para abrir y cerrar y [296 transiciones](research/conexiones.json). Los 466 objetos sin entradas locales pueden intervenir en otras reglas. La cobertura registra SC 25 y SC 26 como parciales. Hay 433 bloques parciales y 1.216 sin revisar.
- Pruebas web de señal, silencio, pausa, regreso, activación de audio, olla, armario y repetición sin cambio. Pasaron los recorridos de apertura, debug, bosque, taberna, crédito, grog, Meathook y viaje. Una primera prueba nativa detectó que el uso de una jarra también activaba la interacción del personaje. Se corrigió el alcance del condicional y se repitió el recorrido.
- Pasaron las 13 pruebas de Windows y las 13 de Linux. El paquete Linux arrancó en Ubuntu sobre WSL con pantalla virtual X11. El ZIP de 1.452 archivos se compiló en un directorio aislado para web y Windows. Los archivos servidos y el ejecutable de Windows coinciden byte a byte con esa reconstrucción. El manifiesto de distribución verifica los 109 recursos de audio editables.
- Queda integrar los demás efectos, validar la fidelidad acústica y continuar la aventura más allá del avistamiento. Sigue pendiente macOS.

## Hito 26 · Música por escena y efectos editables

Versión 0.26.0 para [web](dist/nativo/Isla-0.26.0-web-wasm32.zip), [Windows](dist/nativo/Isla-0.26.0-Windows-x64.zip) y [Linux](dist/nativo/x86_64/Isla-0.26.0-Linux-x86_64.tar.gz). [Proyecto editable](dist/nativo/Isla-0.26.0-fuentes.zip) y [verificación](dist/nativo/Isla-0.26.0-verificacion.json).

- La cabecera del segundo capítulo usa la partitura 105 en lugar de la 104. El debate de la tripulación inicia la 102, el bosque comparte la 109 entre sus 20 variantes y la tienda de vudú y la secuencia de la olla usan la 115. La [tabla de sonido](research/temas.json) vincula 73 llamadas de inicio o parada a 20 partituras. Diez están conectadas al motor.
- [Indicador de música](docs/motor.md#música-en-la-web) y reactivación de audio suspendido. Chromium comprobó señal, silencio, pausa, regreso, reactivación y la transición entre escenas. Pasaron las pruebas web de apertura, debug, bosque y viaje y las 12 pruebas de cada compilación de Windows y Linux. El paquete Linux arrancó en Ubuntu sobre WSL con X11 virtual.
- [Efectos AD](assets/sounds) con 68 JSON editables, 109 voces, 121 segmentos de instrumento y 124 cambios. [Prueba de edición y reconstrucción](tests/efectos.py). El [análisis del controlador](research/controlador_ad.py) identifica prioridad, grupos, bucles y modulación. Falta reproducir estos efectos y contrastar el [modelo de tiempos](research/reloj_ad.json) con audio de la copia original.
- La cobertura sigue en 431 bloques parciales y 1.218 sin revisar. Las pruebas de sonido y los recursos extraídos no equivalen a nuevos puzles jugables. Continúan pendientes el desembarco, las siguientes zonas, la fidelidad al original y las compilaciones de macOS.

## Hito 25 · Selector de escenas y llegada a la isla

Versión 0.25.0 para [Windows](dist/nativo/Isla-0.25.0-Windows-x64.zip), [web](dist/nativo/Isla-0.25.0-web-wasm32.zip) y [Linux](dist/nativo/x86_64/Isla-0.25.0-Linux-x86_64.tar.gz). [Proyecto editable](dist/nativo/Isla-0.25.0-fuentes.zip).

- **F8** abre el [selector de escenas](docs/motor.md#modo-debug) con 18 destinos. La web añade un botón accesible por tacto. Las [partidas preparadas](game/debug.hpp) pasan por el lector habitual antes de reemplazar la escena. La partida anterior permanece en memoria hasta pulsar F9. El guardado temporal se descarta al volver. [Prueba nativa](tests/debug.cpp) y [prueba del navegador](tests/debug.py).
- La [olla](game/puzzles/sopa.hpp) reconoce ocho grupos, permite guardar a mitad de la mezcla y da paso a la secuencia del viaje, el despertar y la vista de la isla desde cubierta. El guardado ISLA 23 sigue leyendo las versiones 1 a 22. El [editor](editor/README.md) permite modificar los 35 textos de esta secuencia.
- [Pruebas de la receta](tests/sopa.cpp), [recorrido web](tests/viaje.py) y [contraste de scripts](research/sopa.py). La [cobertura](research/cobertura.py) registra 431 bloques parciales y 1.218 sin revisar. Los puntos de depuración no cuentan como bloques reconstruidos.
- Pasaron las 12 pruebas nativas en Windows y Linux (Ubuntu sobre WSL), el arranque en X11 virtual y las pruebas web de debug, viaje, apertura, crédito, puente, gobernadora, astillero y Meathook. En Chromium se comprobaron también los 18 destinos a 390 px de ancho. La música se pausa en el selector. El mirador solo tiene música durante la introducción. El bar y el mapa permiten comprobar la señal de audio.
- [Análisis por lotes](research/lotes.py) de 1.218 bloques pendientes. Hay 466 sin instrucciones visibles, 227 agrupados en 54 formas repetidas y 525 de forma única. Se contrastaron 26 transiciones directas con el inventario, incluidas 10 pendientes. La prueba detectó la referencia del mapa a la variante 218 del bosque, que comparte los objetos de la sala 58.
- Pendientes el desembarco, conversaciones, combinaciones adicionales, fidelidad de animaciones y sonido, el resto de capítulos y validar macOS.

## Hito 24 · El barco y el pergamino

Versión 0.24.0 para [Windows](dist/nativo/Isla-0.24.0-Windows-x64.zip), [web](dist/nativo/Isla-0.24.0-web-wasm32.zip) y [Linux](dist/nativo/x86_64/Isla-0.24.0-Linux-x86_64.tar.gz). [Proyecto editable](dist/nativo/Isla-0.24.0-fuentes.zip) y [recorrido de la llave](docs/motor.md#encontrar-la-receta).

- [La navegación](game/rooms/costa.hpp) conecta camarote, cubierta, mástil, entrepuente, cocina y bodega. Se pueden recoger la bandera, el vino y la cacerola. Abrir la caja de cereales da un premio que sirve como llave incluso sin examinarlo. Permite sacar el baúl del armario, abrirlo, conseguir la canela y leer la receta. [El estado de los objetos](game/puzzles/receta.hpp) se conserva en ISLA 22. Se admiten partidas 1 a 21.
- [La prueba nativa](tests/pueblo.cpp) atraviesa los cinco pares de accesos en ambos sentidos, guarda y carga en todas las salas y abre el armario con y sin identificar el premio. Se mantienen los resultados de las pruebas de pirata. Se usan marcas preparadas para el reclutamiento. Siguen pendientes una partida seguida desde el inicio, la preparación de la receta, la tripulación, otros objetos de la bodega, sonidos, tiempos, los gestos del traslado del baúl y el resto de capítulos.
- Pasaron diez pruebas en Windows y diez en Ubuntu 24.04 sobre WSL. El paquete Linux arrancó en X11 virtual. Windows se recompiló desde el ZIP de fuentes en un directorio temporal con el SDK y SDL. Las diez pruebas pasaron y el ejecutable y la licencia fueron idénticos a los del paquete normal. SHA-256 de isla.exe `75fa06a277b387dd60b82f320d5f62887bfc54b9c1afca9fe1ea3d1259870c6d`. El ZIP aislado contiene los mismos 1.333 archivos que el entregable. macOS sigue sin verificar.
- [La investigación](research/zarpar.py) contrasta las 68 entradas de cubierta y camarote y las 51 del embarque. El [inventario de cobertura](research/cobertura.csv) registra 423 bloques con implementación parcial y 1.226 sin revisar. Ninguno está certificado.
- [El editor de salas](http://127.0.0.1:8139/salas) permite cambiar el rectángulo de clic, el destino y la orientación de 30 objetos del mirador y el barco. No mueve los dibujos ni modifica los polígonos de movimiento. [La prueba](tests/editor_salas.py) usa una copia temporal, modifica el cajón, comprueba los datos, el respaldo y el conflicto entre revisiones, recarga y verifica que el nuevo rectángulo y destino aparecen en el C++ generado. La prueba de diálogos comprueba las nuevas vistas y la edición del pergamino.
- El cotejo de capturas reveló que el baúl aparecía dentro del armario después de retirarlo. Se corrigieron las capas 86 y 87 y se añadió una comprobación de píxeles antes y después del traslado. Al dejar el baúl se bloquea el paso 10. Ahora se rodea por 8 y 9. El recorrido nativo prueba el desvío tras cargar y volver desde cubierta.
- El [manifiesto de distribución](dist/nativo/Isla-0.24.0-verificacion.json) registra los SHA-256 de los cuatro paquetes y los binarios. [La comprobación](tests/distribucion.py) compara el ZIP editable con las fuentes, los ficheros web servidos con el paquete y los ejecutables de Windows y WebAssembly con sus compilaciones locales.
- En Chromium pasaron viaje, puente, gobernadora, astillero, meathook, web y credito sobre el paquete final. [Viaje](tests/viaje.py) comprueba las capas del armario, recorre los diez accesos, lee el papel y recarga un guardado de cocina para abrir directamente el cereal en el estante. [La comparación del pergamino](research/pergamino.py) no encontró diferencias en los 64.000 píxeles del editor ni en los 256.000 de la web a doble escala respecto a la composición calculada con EN 84 y los recursos extraídos. Falta comparar con una ejecución DOS para confirmar el redondeo del centrado.

## Hito 23 · Salida de Mêlée y diario de navegación

Versión 0.23.0 para [Windows](dist/nativo/Isla-0.23.0-Windows-x64.zip), [web](dist/nativo/Isla-0.23.0-web-wasm32.zip) y [Linux](dist/nativo/x86_64/Isla-0.23.0-Linux-x86_64.tar.gz). [Proyecto editable](dist/nativo/Isla-0.23.0-fuentes.zip) y [recorrido](docs/motor.md#zarpar-y-leer-el-diario).

- El mapa y las escaleras del mirador activan [el embarque](game/cinematics/viaje.hpp) si se han completado las tres pruebas, se ha comprado el barco y están reclutados Otis, Carla y Meathook. Hay dos decisiones con cuatro opciones cada una, una transición de capítulo y una discusión en cubierta. El control vuelve al jugador en el camarote. Allí se puede abrir el cajón, examinarlo, leer el libro y obtener el marcapágina. El inventario cambia al embarcar. ISLA 21 conserva el estado de los objetos del camarote y lee las versiones 1 a 20.
- [La prueba de integración](tests/pueblo.cpp) continúa desde la compra. Prepara las marcas de reclutamiento y reposiciona al personaje para comprobar las dos rutas. Comprueba también que Esc respeta las elecciones, se muestra el título con música, se pasa por la travesía, hay diálogo en cubierta y se recuperan los objetos al cargar en las dos salas. Este recorrido no certifica una partida completa.
- [La investigación](research/zarpar.py) contrasta las 51 entradas de la salida y las 37 del viaje y camarote con los textos extraídos. Verifica los accesos del barco en ambos sentidos en los listados. El editor ya admite 26 libros. La prueba verifica la carga de los cuatro fondos de esta secuencia en el editor.
- [Cobertura](research/cobertura.csv) de 1.649 bloques. Hay 398 con implementación parcial y 1.251 sin revisar. Ninguno está certificado. Faltan el resto del barco, la receta, la conversación libre con la tripulación, usos y objetos del inventario, sonido y cotejo de las animaciones y tiempos. La cubierta solo está habilitada en su tramo inicial. macOS sigue sin verificar.
- Pasaron diez pruebas en Windows y diez en Ubuntu 24.04 sobre WSL. El paquete Linux arrancó en X11 virtual. Windows se recompiló desde el ZIP de fuentes en un directorio temporal con el SDK y SDL. Repitió las diez pruebas y la comparación de paquetes devolvió idénticos binario y licencia. SHA-256 de isla.exe `541ad2d15d53a885da9a9c65866a78f49cfc2cd42296d46ea5e4417fedc005d7`. Después solo se actualizaron el editor y las pruebas Python del ZIP. El paquete final contiene 1.329 archivos y genera los mismos recursos que Windows y web.
- En Chromium pasaron [viaje](tests/viaje.py), web, puente, gobernadora, astillero, meathook y credito. La prueba de viaje carga una partida preparada en el mapa en (76,120), comprueba las cuatro filas de cada elección, la pantalla de título, texto del diario y estado guardado en las salas 7 y 19. Se revisaron las capturas del embarque, debate, camarote, diario y cubierta. Se compararon el HTML, JavaScript y WebAssembly servidos por 8138 con el ZIP. SHA-256 de isla.wasm `1c35e3ba82922c19bf03b3ac2b84b8b358ef922502154f045c7425630db6395b`.

## Hito 22 · Stan y el Mono del Mar

Versión 0.22.0 para [Windows](dist/nativo/Isla-0.22.0-Windows-x64.zip), [web](dist/nativo/Isla-0.22.0-web-wasm32.zip) y [Linux](dist/nativo/x86_64/Isla-0.22.0-Linux-x86_64.tar.gz). [Proyecto editable](dist/nativo/Isla-0.22.0-fuentes.zip) y [ruta de compra](docs/motor.md#comprar-el-mono-del-mar).

- Las luces del mapa llevan a la sala 59. Tras las tres pruebas, [Stan](game/rooms/astillero.hpp) permite elegir barco y preguntar por el crédito. La petición desbloquea las dos demostraciones en la tienda. El tendero usa su propia ruta detrás del mostrador y la escala de la planta superior. Al volver al astillero se puede entregar la carta por el Mono del Mar, rechazar extras, consultar el precio, hacer ofertas o marcharse. ISLA 20 conserva el regateo, la tarjeta, la brújula y la venta. La carta se consume al cerrar el trato.
- El [recorrido nativo](tests/pueblo.cpp) parte de una partida con las tres pruebas y la noticia del secuestro. Reposiciona al personaje entre el mapa y la tienda. Obtiene la recomendación de Stan, lee los cambios de orientación del tendero, reproduce los giros y prueba que otro barco rechaza la carta. Regatea, sale, comprueba los datos guardados, vuelve, compra y verifica la recarga y una visita posterior. Se conserva el dinero en efectivo.
- Pasaron diez pruebas en Windows. En Ubuntu 24.04 sobre WSL pasaron nueve en la compilación aislada y la prueba de salida se compiló y pasó por separado. El paquete Linux arrancó en X11 virtual. La prueba del editor pasó con 25 libros. macOS sigue sin verificar.
- Se extrajo el ZIP de 1.326 archivos con [la prueba aislada](tests/aislado.py), definiendo ISLA_SOURCE_ZIP como dist/nativo/Isla-0.22.0-fuentes.zip e ISLA_VERIFY_DIR como verificacion22. Windows compiló desde esa copia, volvió a pasar las diez pruebas y produjo el mismo ejecutable y licencia al [comparar los paquetes](tests/comparar.py). SHA-256 de isla.exe `8a383c1e4d2a6c679ccb4991c33e7fb0d4bffcf9ffd5ec15368a70a7fdc6e03c`.
- Seis pruebas de Chromium pasaron sobre el paquete final. Se ejecutaron astillero, credito, web, meathook, puente y gobernadora. [Astillero](tests/astillero.py) fija la combinación y las posiciones del mapa y de la tienda. Comprueba en pantalla las dos direcciones de la manija, la venta y la recuperación del inventario tras cargar. Los archivos servidos en 8138 coinciden con el paquete web. SHA-256 de isla.wasm `cebdb06cf9f9f8d13f394a2582b789d0ffe2aaeef5578e81b7f4be7aae037a3b`.
- Se contrastaron 203 entradas de Stan y 19 descripciones. El [inventario de cobertura](research/cobertura.csv) registra 384 bloques parciales y 1.265 sin revisar. Ninguno está certificado. Faltan respuestas alternativas, algunas interacciones, sincronización, gestos y sonidos. El coste inicial de las luces se supone cero a falta de contrastarlo en DOS.
- El [modelo de la salida](game/cinematics/zarpar.hpp) se prueba por separado con las 64 combinaciones de condiciones y las 16 parejas de respuestas. Se han contrastado 51 entradas en [el guion](game/dialogues/zarpar.json). El juego aún no inicia el embarque. Falta integrar los dos accesos al muelle, la puesta en escena, la transferencia del inventario y el paso a la sala 19.

## Hito 21 · La caja fuerte y la carta de crédito

Versión 0.21.0 para [Windows](dist/nativo/Isla-0.21.0-Windows-x64.zip), [web](dist/nativo/Isla-0.21.0-web-wasm32.zip) y [Linux](dist/nativo/x86_64/Isla-0.21.0-Linux-x86_64.tar.gz). [Proyecto editable](dist/nativo/Isla-0.21.0-fuentes.zip) y [controles](docs/motor.md#la-caja-fuerte).

- El [tendero](game/rooms/tienda.hpp) vigila la manija. Al preguntar por la Sword Master se ausenta. Se puede girar la manija, abrir la caja, leer la carta y llamarlo con la campanilla. ISLA 19 guarda los cuatro tramos de la combinación, el historial de giros parciales y el estado de la tienda. Las partidas anteriores generan la combinación en la tienda.
- El [recorrido nativo](tests/pueblo.cpp) compra la espada y comprueba que la petición de crédito está oculta. En una copia prepara el aviso de Stan, elige la petición y compara los fotogramas de las dos demostraciones. Comprueba la salida, la carga a mitad de combinación, la nota y el regreso. Pasaron nueve pruebas en Windows y nueve en Ubuntu 24.04 sobre WSL. El paquete Linux arrancó en X11 virtual. Falta validar macOS.
- Pasaron seis pruebas en Chromium (credito, tienda, web, gobernadora, puente y meathook). La [prueba de la caja en Chromium](tests/credito.py) empieza en la tienda con el tendero fuera y una combinación conocida. Recarga tras el primer giro y tras obtener la nota. Compara los píxeles de la manija, la apertura y el texto. El ZIP de fuentes regeneró los recursos de Windows y web sin diferencias. El servidor entregó los mismos archivos que el paquete web. SHA-256 de isla.wasm `760b499b0346a4bc9ecbeac3f91d8eb8ff36809ad0c1ba866a3154ac81fe6570`.
- Se verificaron [203 entradas de Stan](game/dialogues/stan.json) contra la extracción. El editor permite cambiarlas y previsualizarlas en el astillero. Su prueba pasó con 24 libros. La cobertura registra 366 bloques parciales y 1.283 sin revisar, sin bloques certificados.
- La sala 59 sigue pendiente. Desde una partida nueva aún no se puede pedir a Stan que indique dónde obtener financiación. El modelo de regateo se prueba por separado. Faltan la compra del barco, el recorrido del tendero hasta Carla, reacciones a los hurtos, variantes de visitas, sonido y comparación de posiciones y tiempos con DOS.

## Hito 20 · La tienda vudú y Meathook

Versión 0.20.0 para [Windows](dist/nativo/Isla-0.20.0-Windows-x64.zip), [web](dist/nativo/Isla-0.20.0-web-wasm32.zip) y [Linux](dist/nativo/x86_64/Isla-0.20.0-Linux-x86_64.tar.gz). [Proyecto editable](dist/nativo/Isla-0.20.0-fuentes.zip) y [controles](docs/motor.md#reclutar-a-meathook).

- Se puede entrar a la tienda vudú desde la calle, coger el pollo y consultar a la adivina. El pollo permite cruzar el cable en los dos sentidos. En casa de Meathook se puede hablar, aceptar el desafío, retirarse, volver a intentarlo y reclutarlo. La salida comprueba si corresponde mostrar el escondrijo. El formato ISLA 18 conserva estos estados y admite partidas anteriores.
- [Recorrido nativo](tests/pueblo.cpp) con las pruebas y la nota preparadas. Comprueba la tienda desde la calle y, tras situar al personaje en la costa, la ida y vuelta hasta el mapa. [Pruebas de sala](tests/isla.cpp) cubren también la visibilidad del pollo. Pasaron nueve pruebas en Windows y siete en Ubuntu 24.04 sobre WSL. El paquete Linux arrancó con X11 virtual. Faltan audio e interacción en escritorio y validar macOS.
- La compilación web aislada y la normal dieron archivos idénticos al [comparar los paquetes](tests/comparar.py). El servidor local entregó el mismo WebAssembly con SHA-256 `8ac196ef9687cc714abb7a05e5d37533916b6f7ff6b21fc005075f39d0e2bd7c`. El ZIP de fuentes regeneró los recursos de Windows y web. El editor pasó su prueba con 23 libros de diálogos.
- Pasaron once pruebas en Chromium sobre la web empaquetada. Se ejecutaron meathook, web, taberna, grog, gobernadora, puente, carcel, tripulacion, carla, secuestro y muelle. [Meathook](tests/meathook.py) usa partidas preparadas en la tienda y en la costa. Comprueba el cruce, la recarga durante el desafío y la incorporación a la tripulación. En la captura hook-bird.png Guybrush tapa parte del pájaro. Queda ajustar su posición.
- Los modelos de [caja fuerte](game/puzzles/credito.hpp) y [regateo](game/puzzles/stan.hpp) se probaron por separado en Windows y Linux con 256 combinaciones de giros y 128 selecciones de extras. Falta integrarlos con la tienda, la carta de crédito y Stan. El precio de las luces sigue pendiente de confirmar.
- [Cobertura](research/cobertura.csv) registra 361 bloques parciales, incluidos los modelos aislados, 1.288 sin revisar y ninguno certificado. Faltan ramas de conversación, poses, tiempos, sonido y comparación audiovisual con DOS. La compra del barco y la aventura completa siguen pendientes.

## Hito 19 · Las jarras y la liberación de Otis

Versión 0.19.0 para [Windows](dist/nativo/Isla-0.19.0-Windows-x64.zip), [web](dist/nativo/Isla-0.19.0-web-wasm32.zip) y [Linux](dist/nativo/x86_64/Isla-0.19.0-Linux-x86_64.tar.gz). [Proyecto editable](dist/nativo/Isla-0.19.0-fuentes.zip) y [controles](docs/motor.md#liberar-a-otis).

- El bar cambia al completar las tres pruebas. Se pueden coger cinco jarras, llenar una en la cocina, trasvasar el grog y abrir cada celda por separado. La conversación sobre la nota permite obtener la promesa de Otis. La primera salida tras reclutarlo muestra el escondrijo si no se vio con Carla. ISLA 17 guarda el estado y la corrosión de cada partida. Se comprobó la migración desde ISLA 16.
- [Recorrido nativo](tests/pueblo.cpp) desde un estado preparado con las tres pruebas y la nota. La prueba entra en la cocina desde el bar, sale por el muelle, cruza ambas calles y comprueba las dos celdas en ramas separadas. Siete pruebas pasaron en Windows y siete en Linux. Linux se compiló con una copia aislada de las fuentes en Ubuntu 24.04 sobre WSL. El paquete extraído arrancó en X11 virtual.
- Diez pruebas en Chromium pasaron sobre WebAssembly. Se ejecutaron grog, tripulacion, carla, web, secuestro, muelle, taberna, carcel, gobernadora y puente. [Grog](tests/grog.py) usa posiciones preparadas para comprobar recogida, trasvase, carga en la cárcel y los dos desenlaces con Otis. La prueba del editor también pasó en una copia temporal.
- [Empaquetado de fuentes](tools/fuentes.py) extrae el ZIP en una carpeta temporal y regenera recursos.hpp. El resultado coincide byte a byte con los de Windows y web. No se repitió la compilación aislada completa de esas dos plataformas en este hito. macOS sigue sin verificar.
- Se contrastaron 54 entradas del libro de grog. [Cobertura](research/cobertura.csv) registra 306 bloques parciales y 1.343 sin revisar, sin bloques certificados como completos. Faltan ramas del cocinero, la reacción del jarrón, poses, ajuste de puertas y tiempos, y la comparación audiovisual con DOS. Quedan Meathook, la compra del barco y el resto de la aventura.

## Hito 18 · Carla se une a la tripulación

La versión 0.18.0 para [Windows](dist/nativo/Isla-0.18.0-Windows-x64.zip), [Linux x64](dist/nativo/x86_64/Isla-0.18.0-Linux-x86_64.tar.gz) y [web](dist/nativo/Isla-0.18.0-web-wasm32.zip) permite [reclutar a Carla](game/rooms/carla.hpp) por conversación o entregándole la nota. La primera salida tras reclutarla da paso al [escondrijo de LeChuck](game/cinematics/barco.hpp). ISLA 16 conserva ambos sucesos y permite cargar las versiones anteriores.

- tests/pueblo.cpp cubre ambas rutas desde un guardado con nota, agota las preguntas opcionales, reproduce la secuencia completa y la salta en otra ejecución. Confirma la ausencia de Carla tras regresar y que el escondrijo no se repite. tests/isla.cpp comprueba migración desde ISLA 15 y rechazo del reclutamiento sin nota.
- En Chromium, tests/tripulacion.py parte de una partida preparada, recluta por ambas vías, recarga y sale por el camino. [Entrega](build/crew-note.png) · [Conversación](build/crew-options.png) · [Camarote](build/crew-cabin.png). La revisión visual reveló una orden visible en el título y el traje de duelo durante la lectura. Se corrigieron y se repitieron las pruebas. Pasaron también Carla, mirador, secuestro, muelle, taberna, cárcel, gobernadora y puente. La primera prueba de la cárcel agotó el tiempo de recarga durante la recompilación.
- tests/aislado.py compiló los paquetes corregidos sin los archivos originales, en una carpeta temporal con fuentes, recursos, pruebas y SDL. Se usó ISLA_VERIFY_DIR=verificacion18 para separar las dos revisiones. Se copiaron los ZIP finales a build/verificacion. tests/comparar.py confirmó la igualdad SHA-256 de cada archivo. isla.exe tiene la huella `44d1d5da4404a9c6f921bccd663d874ee258252ecd39e11099863e8ab577d06b` e isla.wasm `5b93f318294ff81d54b854446b021f3f8d966e23a953a2c073099292bf67fdd7`.
- Linux x64 se compiló con GCC 13.3 y SDL 3.2.20 en Ubuntu 24.04 sobre WSL, en una carpeta temporal sin originales. Pasaron las siete pruebas de CTest. tests/paquete-linux.py extrajo el binario, comprobó la arquitectura y el enlace de SDL y presentó el primer fotograma por X11 con Xvfb sin usar la ruta de bibliotecas de compilación. SHA-256 del ejecutable `61fdd83f43a303abaa5a46303f1d5c0b0c863fddb21e14b8ef64a2e01a6b60b7`. Faltan audio, partida interactiva en un escritorio Linux, una segunda compilación para comparar el resultado y ambas arquitecturas de macOS.
- research/tripulacion.py --comparar contrastó 25 intervenciones de los dos guiones de Carla y 21 del escondrijo. El editor pasó las pruebas con 21 libros. El diálogo y los trajes son editables, pero aún faltan ajustes de animación, posiciones y música de la escena.
- Como trabajo previo a Otis, [el modelo de las jarras](game/puzzles/grog.hpp) y [sus pruebas](tests/grog.cpp) cubren el desgaste por sala, trasvase, pérdida del recipiente, dos celdas y persistencia aislada. Pasaron las siete pruebas de Windows, seis de la versión jugable y una del modelo independiente. El puzle aún no está conectado a la interfaz, el inventario ni la partida de la aventura. [Cobertura](research/cobertura.csv) registra 296 bloques parciales, incluidos tres de ese modelo, y 1.353 sin revisar. Ninguno está certificado como completo.

## Hito 17 · La noticia del secuestro y la nota de LeChuck

La versión 0.17.0 para [Windows](dist/nativo/Isla-0.17.0-Windows-x64.zip) y [web](dist/nativo/Isla-0.17.0-web-wasm32.zip) activa la partida del barco y la conversación con el vigía al completar las pruebas. [Secuencia](game/cinematics/muelle.hpp) · [Entradas e inventario](game/rooms/costa.hpp) · [Guion](game/dialogues/muelle.json).

- Si el robo es la última prueba, la escena sigue al ascenso desde el fondo del mar. En los demás casos se activa al volver desde el mapa, el mirador o el arco de la calle. El vigía da la nota tras una de cuatro respuestas. ISLA 15 conserva la entrega y evita repetir la secuencia. ISLA 14 y anteriores no guardaban esta información y se cargan sin nota.
- Pasaron las seis pruebas de Windows. tests/pueblo.cpp simula las dos variantes, contrasta las cuatro respuestas, comprueba la entrega con y sin salto, lee las cuatro páginas tras recargar y verifica que volver por las escaleras no repite el secuestro. Combina recorrido jugable con preparación de estados para el final alternativo. tests/isla.cpp comprueba migración y rechazo de una nota sin pruebas completadas.
- En Chromium, tests/secuestro.py partió de estados preparados con las tres pruebas y sin nota, recorrió los tres accesos y verificó el guardado y la recarga. Se inspeccionaron [el barco](build/kidnap-ship-85.png), [la nota](build/kidnap-letter.png) y [la firma](build/kidnap-signature.png). También pasaron editor, web, muelle, taberna, cárcel y puente. Se corrigieron los datos de migración de ISLA 8 y la espera hasta el inicio de la cinemática.
- research/muelle.py --check --comparar verificó 97 intervenciones y las condiciones de entrada. [Cobertura](research/cobertura.csv) registra 291 bloques parciales y 1.358 sin revisar. Ninguno está certificado como completo.
- Se verificó la integridad de ambos ZIP y la igualdad con los archivos compilados. SHA-256 de isla.exe `9c0c6191649aa247dac1fecb4e70610e842d98f0efa784c8ef7a7d37cc1edd11` y de isla.wasm `9067246d6a6043542c0187fa53ceab601a6013cfbbafb231e7f19b6998b5a1ce`. Falta recompilar esta versión en aislamiento y validar macOS y Linux.
- La posición de los actores, los tiempos y la lectura son aproximados. Faltan efectos y sincronización de sonido. El indicador de la nota agrupa la partida del barco y la noticia del secuestro. Quedan los cambios en el resto de la isla, el reclutamiento, la compra del barco y la partida con la tripulación.

## Hito 16 · El muelle y el fondo del mar

La versión 0.16.0 para [Windows](dist/nativo/Isla-0.16.0-Windows-x64.zip) y [web](dist/nativo/Isla-0.16.0-web-wasm32.zip) conecta la puerta 633 con el muelle y el fondo del mar. [Secuencia C++](game/cinematics/muelle.hpp) · [Guion editable](game/dialogues/muelle.json) · [Guía](docs/motor.md).

- El sheriff acepta cuatro respuestas. Guybrush queda sujeto al ídolo y puede examinar objetos. Coger el ídolo detiene el temporizador, permite recuperar la espada si la llevaba y da paso al ascenso. La prueba de robo pasa al estado adquirido al volver a la superficie. La conversación posterior depende de las otras dos pruebas.
- Pasaron las seis pruebas de Windows. La prueba ampliada tests/pueblo.cpp recorre la puerta, comprueba los cuatro desvíos de diálogo, el aviso a los ocho minutos y el ahogamiento a los diez mediante pasos de simulación. También comprueba el rescate con y sin espada, la escalera bloqueada, el regreso a la sala 33 y el guardado.
- En Chromium, tests/muelle.py cargó una partida preparada en el vestíbulo, eligió la primera respuesta y saltó parte de la cinemática. Comprobó la aparición de texto al intentar subir atado, recuperó el ídolo y verificó que se conserva la prueba tras recargar en el muelle. [Captura del aviso](build/pier-tied.png). tests/editor.py pasó con los diecinueve guiones.
- research/muelle.py --check --comparar contrastó 93 intervenciones. [Cobertura](research/cobertura.csv) registra 289 bloques parciales y 1.360 sin revisar. Ninguno está certificado como completo.
- Se verificó la integridad de ambos ZIP y la igualdad de los binarios empaquetados con los compilados. SHA-256 de isla.exe `a061e3d19a2f1dd58a6356399672377733733a19f26fa3fa6fa074aabe3f1ed0` y de isla.wasm `0b92fc88f9d4b3ab25230e7ea6d3fcf4c828f81f52d3371d4c13f3cfce6a3cd9`. Falta repetir la compilación aislada de esta versión y probar macOS y Linux.
- La secuencia suspende el guardado y usa el inventario previo junto con el estado de la prueba. Faltan la identidad independiente del ídolo recuperado, la nota 940, el secuestro cuando otra prueba sea la última y la progresión posterior. Las animaciones, el ahogamiento y los tiempos son aproximados. Faltan la conversación ambiental, cambios de paleta, sonidos y más validación de la rama del vigía.

## Hito 15 · El sheriff y la gobernadora

La versión 0.15.0 para [Windows](dist/nativo/Isla-0.15.0-Windows-x64.zip) y [web](dist/nativo/Isla-0.15.0-web-wasm32.zip) enlaza el robo del ídolo con la intervención del sheriff, cinco explicaciones posibles y tres rondas de conversación en primer plano. La [secuencia en C++](game/cinematics/gobernadora.hpp) usa [69 intervenciones editables](game/dialogues/gobernadora.json). ISLA 14 guarda la explicación elegida. Una partida ISLA 13 con el ídolo permite iniciar el encuentro en el vestíbulo.

- tests/aislado.py recompiló ambas versiones en un directorio temporal sin los originales DOS. tests/comparar.py confirmó que todos los archivos descomprimidos son idénticos a los de la compilación normal. SHA-256 de isla.exe `f49f68249688b78cab79816ee34761d24b3654caac68ff27f9312822f60e7843` y de isla.wasm `93cf17da3db20d8dd099f33f96a4c658c81857117cc9eb0570e8ca76db05f835`.
- Pasaron las seis pruebas de Windows y las dieciséis pruebas del juego en Chromium. Se probó la cárcel con reproducción completa y con salto. tests/gobernadora.py comprobó la migración, la ruta del museo, la recarga y cinco réplicas visualmente distintas con sus correspondientes valores guardados. La prueba espera a que desaparezca el aviso de carga, que puede tapar el diálogo durante 2,4 segundos. tests/editor.py pasó con los dieciocho guiones.
- research/idolo.py contrastó las seis órdenes del robo y las 69 intervenciones con los datos aportados. También pasaron las comprobaciones de cárcel, muelle y [cobertura](research/cobertura.csv). Hay 267 bloques parciales y 1.382 sin revisar. Ninguno está certificado como completo.
- [El análisis del muelle](research/muelle.json) identifica la ruta desde la puerta 633 hasta las salas 83 y 42 y el regreso. En esta versión la puerta todavía lleva al jardín. Faltan la caída al agua, el temporizador, la recuperación del ídolo y el reconocimiento de la tercera prueba. Los recorridos, el parpadeo y los tiempos del encuentro son aproximados. Faltan sonidos, sincronización musical y validación en macOS y Linux.

## Hito 14 · La cárcel, la lima y el ídolo

La versión 0.14.0 para [Windows](dist/nativo/Isla-0.14.0-Windows-x64.zip) y [web](dist/nativo/Isla-0.14.0-web-wasm32.zip) conecta la cárcel con la calle alta. Hablar con el preso habilita la compra de menta por un doblón. El intercambio del repelente por el pastel permite conseguir la lima y volver al vestíbulo para robar el ídolo. [Guía](docs/motor.md) · [Cárcel](game/rooms/carcel.hpp) · [Segundo robo](game/cinematics/idolo.hpp) · [Textos](game/dialogues/carcel.json).

- tests/aislado.py recompiló los paquetes finales en una carpeta temporal sin originales DOS. Las salidas de build/verificacion14 se copiaron a build/verificacion. tests/comparar.py confirmó la igualdad SHA-256 de todos los archivos de los dos paquetes. El ejecutable de Windows tiene la huella `318d410988ae58908192d6a6bfef165bb729aefcf7dde509a7467ce84a9ef529` y el módulo web `62a751a57eed3b8717cf971d64d9ec6fc87589ff258ca12aaa6ef96df50d64f5`.
- Pasaron las seis pruebas de Windows. tests/pueblo.cpp recorre desde el mirador la ruta del despacho, el rechazo inicial del repelente, la compra, la entrega de menta, la pregunta por la lima y el segundo robo. Comprueba el saldo, los cambios de objetos y el guardado. tests/isla.cpp incluye la migración de ISLA 12 a ISLA 13.
- En Chromium, tests/menta.py comprobó el menú antes de conocer al preso, el rechazo sin dinero, el pago de un doblón y la ausencia de cobros repetidos. tests/carcel.py pasó con reproducción completa y con salto. Inicia en la cárcel con menta y repelente, recarga la partida con la lima, sitúa al jugador en el vestíbulo y confirma la persistencia del ídolo después de recargar. tests/editor.py pasó con copias temporales de los diecisiete guiones.
- Pasaron también las pruebas web de tienda, pueblo, Carla, camino, puente, taberna, mirador, despacho, mansión, audio, bosque, circo y mapa. La primera recarga en la prueba del puente agotó el tiempo de espera durante la compilación. Se repitió con el paquete final y pasó.
- [Cobertura](research/cobertura.csv) registra 264 bloques parciales y 1.385 sin revisar. research/idolo.py contrasta las seis órdenes del robo y documenta las cinco explicaciones del vestíbulo y las tres rondas de la sala 23. Estas conversaciones posteriores aún no cuentan como implementadas.
- La versión permite examinar el ídolo. Falta la intervención del sheriff y la gobernadora, la salida con el ídolo y el reconocimiento de la tercera prueba. También quedan ramas de conversación, la liberación del preso y el resto de la aventura. Los tiempos, los movimientos y la iluminación son aproximados. Faltan sonidos y validación en macOS y Linux.

## Hito 13 · Primer intento de robo

La versión 0.13.0 para [Windows](dist/nativo/Isla-0.13.0-Windows-x64.zip) y [web](dist/nativo/Isla-0.13.0-web-wasm32.zip) permite entrar al despacho desde la segunda puerta de la planta baja. El sheriff entra, el cuadro cae, el protagonista recoge el manual y reaparece en la planta superior. [Secuencia C++](game/cinematics/despacho.hpp) · [Textos editables](game/dialogues/despacho.json) · [Guía](docs/motor.md).

- Las compilaciones aisladas sin los archivos DOS produjeron archivos idénticos según tests/comparar.py. En Windows hubo que desactivar el encabezado precompilado y la optimización en SDL_rawinputjoystick.c. La compilación aislada final se generó en build/verificacion13 y se incorporó a build/verificacion para compararla. SHA-256 de isla.exe `ae7b70e551d2255519a663aacc67d7f4eb249ee688306a391365d9fe5d8d71fa`. SHA-256 de isla.wasm `23acd298118e7b4efff776052eeeab255a70ebb44199f4018ea74a610abe3a9f`.
- Pasaron las seis pruebas de Windows. tests/pueblo.cpp recorre la escena completa desde la partida del mirador, prueba el salto antes y después de la intervención del jarrón, comprueba los estados de la mesa y vuelve al jardín. tests/isla.cpp comprueba la lectura del formato anterior ISLA 11.
- En Chromium pasaron tests/despacho.py con y sin `--completa`, mansion.py, web.py, puente.py, taberna.py, carla.py, camino.py, audio_web.py, bosque.py, circo.py, mapa.py, tienda.py y pueblo.py. El ensayo del despacho parte de un guardado preparado. Comprueba el estado persistente, el regreso al piso superior y la recarga. Se revisaron capturas de la entrada del sheriff, las órdenes, la caída, el manual y el inventario.
- tests/editor.py pasó con copias temporales de los dieciséis guiones. La vista del despacho acumula los fragmentos de una orden y adapta la cámara y el estado del cuadro.
- `python research/despacho.py --check --comparar` confirmó la correspondencia de las 19 órdenes, las cinco posiciones de cámara, el inventario y los textos de la secuencia con los datos recuperados.
- [Cobertura](research/cobertura.csv) registra 246 bloques con implementación parcial y 1.403 sin revisar. Los archivos de investigación sobre la cárcel no suman bloques implementados.
- Los diálogos, el ritmo, el desplazamiento de personajes y la caída siguen sujetos a comparación con DOS. Faltan efectos de sonido y vibración. La posición de salida se ajusta al punto transitable cercano (544, 57). La nueva página del inventario agrupa cuatro objetos y permite examinarlos. Queda separar sus estados para los intercambios, implementar la cárcel y la venta de menta, conseguir la lima y volver a por el ídolo. No se han validado macOS ni Linux.

## Hito 12 · Los caniches y el vestíbulo

La versión 0.12.0 para [Windows](dist/nativo/Isla-0.12.0-Windows-x64.zip) y [web](dist/nativo/Isla-0.12.0-web-wasm32.zip) conecta la calle alta con el jardín y el vestíbulo. Se puede combinar el pétalo con la carne en ambos órdenes, alimentar a los caniches, leer el aviso, entrar, recoger el jarrón y volver. Sin condimento, los perros siguen vigilando y hay otra ración en la cocina. [Guía](docs/motor.md) · [Lógica](game/rooms/mansion.hpp) · [Textos](game/dialogues/mansion.json).

- tests/aislado.py recompiló los paquetes en una carpeta temporal sin originales DOS. tests/comparar.py confirmó la igualdad SHA-256 de cada archivo extraído de ambos paquetes, incluidos isla.exe e isla.wasm.
- Las doce pruebas del juego en Chromium pasaron con la versión empaquetada para web (mansión, audio, bosque, tienda, pueblo, circo, mapa, puente, camino, Carla, mirador y taberna).
- Las seis pruebas de Windows pasaron. tests/pueblo.cpp recorre desde el mirador las rutas con carne normal y condimentada y comprueba la reposición en la cocina. tests/mansion.py parte de una partida preparada en la calle alta y verifica la postura de los perros, el aviso, las puertas y la recarga del vestíbulo con la cámara desplazada.
- El formato ISLA 11 conserva siete datos nuevos. El editor permite modificar los quince guiones disponibles y previsualizar el aviso. tests/editor.py pasó con copias temporales.
- research/mansion.py contrasta 27 intervenciones, cinco pistas y ocho rótulos. [Cobertura](research/cobertura.csv) registra 231 bloques parciales y 1.418 sin revisar de 1.649. No se certifica ningún bloque completo.
- Siguen pendientes la secuencia del despacho, el sheriff, la obtención del ídolo y el resto de la aventura. [La investigación del despacho](research/despacho.json) documenta 17 acciones automáticas, aún sin ejecución en C++. Faltan la comparación con DOS de los tiempos y las animaciones, el sonido de la escena y la validación en macOS y Linux.

## Hito 11 · La prueba de esgrima

La versión 0.11.0 para [Windows](dist/nativo/Isla-0.11.0-Windows-x64.zip) y [web](dist/nativo/Isla-0.11.0-web-wasm32.zip) permite visitar a Carla, desafiarla, obtener la camiseta 721 y enseñar la prueba a los piratas del bar. Se conservan las dos camisetas por separado. [Guía](docs/motor.md), [encuentro](game/rooms/carla.hpp) y [reglas](game/dialogues/duelos.hpp).

- tests/aislado.py recompiló el juego en una carpeta temporal sin los archivos DOS. tests/comparar.py verificó los SHA-256 de todos los archivos de ambos paquetes, incluido el ejecutable nativo y el módulo WebAssembly.
- Pasaron once pruebas del juego en Chromium (Carla, puente, camino, web, taberna, audio, bosque, tienda, pueblo, circo y mapa) y la del editor en copias temporales.
- Seis pruebas nativas superadas en ambos directorios. En tests/pueblo.cpp se continúa desde una partida del recorrido del mirador, migrada desde ISLA 8 tras la clase. Se ganaron tres duelos del camino y se perdieron cuatro. Con las siete réplicas aprendidas, el jugador perdió dos veces contra Carla antes de vencerla. La prueba atraviesa otra vez el bosque en cada revancha. Comprueba el guardado al salir, lee la camiseta, vuelve a la taberna y verifica la aceptación. También prueba los rechazos sin espada, sin entrenamiento y con menos de tres victorias.
- tests/carla.py empieza junto a la casa con todas las respuestas conocidas. Comprueba el rechazo con dos victorias, el acceso con tres, los cinco aciertos mediante el menú desplazable, la recompensa y la recarga. [Duelo](build/carla-options1.png) y [lectura de la camiseta](build/carla-read.png). La prueba de navegador no sustituye al recorrido nativo.
- El guardado ISLA 10 añade la memoria de Carla y lee las versiones 1 a 9. La prueba aislada de la taberna ahora prepara también los requisitos de esgrima correspondientes a la recompensa.
- [Trazabilidad](research/cobertura.csv) de 1.649 bloques con 214 vínculos parciales y 1.435 sin revisar. Las poses, tiempos y retirada a la casa siguen aproximados. Faltan efectos de sonido, la visita del tendero, el reclutamiento, la respuesta sin confirmar al ataque 33 y la comprobación completa frente al original. El acceso a la mansión está investigado, pendiente de implementación.

## Hito 10 · Duelos en los caminos

La versión 0.10.0 para [Windows](dist/nativo/Isla-0.10.0-Windows-x64.zip) y [web](dist/nativo/Isla-0.10.0-web-wasm32.zip) conecta el mapa con la sala 49. Tras entrenar, selecciona a un viajero o espera en el cruce. [Controles](docs/motor.md) y [código del encuentro](game/rooms/camino.hpp).

- tests/aislado.py reconstruyó ambas plataformas en una carpeta temporal sin los ejecutables y archivos de datos DOS. tests/comparar.py verificó que el contenido de cada paquete coincide por SHA-256 con la compilación local. La carpeta se creó antes de añadir carla.json, archivo que 0.10.0 solo usa en el editor.
- Seis pruebas nativas superadas en ambos directorios. En tests/pueblo.cpp una partida con las dos respuestas iniciales sale de la escuela y elige las frases con el ratón y las teclas de desplazamiento. Consiguió tres victorias después de cuatro derrotas y aprendió cinco respuestas más. Comprueba el guardado tras cada duelo. Otra rama prueba la rendición, bloquea el guardado durante el encuentro y retorna al punto inicial.
- En Chromium pasaron camino, puente y mapa. tests/camino.py prepara la partida a la salida del curso, espera a un viajero en el cruce, desafía al rival, usa un insulto genérico, aprende otro, se rinde y verifica el guardado tras recargar. Se inspeccionaron las capturas del [intercambio](build/road-animation.png) y de ambos menús.
- El editor pasó las pruebas con catorce guiones. Las 45 intervenciones nuevas de Carla están preparadas para el siguiente hito y todavía no forman parte del juego compilado.
- [Trazabilidad](research/cobertura.csv) de 1.649 bloques con 206 vínculos parciales y 1.443 sin revisar. Las poses, pausas, recorridos y tiempos son aproximados. Faltan los sonidos del duelo y la persistencia de los viajeros y de las conversaciones del camino. La maestra y la entrega de la camiseta 721 siguen pendientes.

## Desarrollo tras 0.9.0 · Memoria de esgrima

La escuela ahora escribe las dos parejas iniciales directamente en [el registro de esgrima](game/dialogues/duelos.hpp). ISLA 9 guarda por separado los ataques comunes, las réplicas, las frases de la maestra y los totales de victorias y derrotas. Los guardados ISLA 8 con la lección superada recuperan los dos pares. Una partida ISLA 9 requiere el ejecutable de desarrollo o la web recompilada. Los ZIP 0.9.0 siguen siendo la entrega anterior.

- Se recompilaron Windows x64 y WebAssembly. Pasaron las seis pruebas nativas. tests/pueblo.cpp comprueba aprendizaje, repetición, rendición, exclusión de frases ya usadas, cambio de turno, tres victorias y cinco respuestas a la maestra. Ejecuta las reglas directamente después de la clase. Los encuentros aún no son jugables.
- En Chromium se comprobó la migración de ISLA 8 con recarga y saldo de 173, el guardado del muelle, la conservación de las opciones de la taberna y el recorrido del bosque hasta el claro del tesoro. El editor pasó las pruebas con trece guiones y 58 frases de duelo sin duplicar la petición de repetición. Al regenerar recursos.hpp se obtuvo el mismo SHA-256 que en ambas compilaciones.
- [Trazabilidad](research/cobertura.csv) de 1.649 bloques con 198 vínculos parciales y 1.451 sin revisar. research/duelos.py comprueba las condiciones de aprendizaje y los umbrales contra los guiones extraídos. Faltan la respuesta al ataque 33, los viajeros de la isla, los menús, las escenas de los duelos y la entrega del objeto 721. [Evidencias](research/README.md).

## Hito 9 · El puente y la escuela de esgrima

En la [versión 0.9.0](dist/nativo/) se puede entregar el arenque al duende, visitar la casa, pagar una clase, mostrar la espada y entrenar en el gimnasio. [Guía de juego](docs/motor.md). El código está en [puente.hpp](game/rooms/puente.hpp) y [gimnasio.hpp](game/rooms/gimnasio.hpp). El formato ISLA 8 conserva el peaje y el entrenamiento y lee las versiones 1 a 7.

- tests/pueblo.cpp recorre desde el mirador la cocina, el circo, la compra del mapa, la pala y la espada, la excavación, el puente, la escuela y el regreso al bar. Verifica que ofrecer dinero al duende no reduce el saldo, que el arenque se consume una vez y que tras la clase quedan 173 de los 203 doblones. Comprueba también el umbral de pago con 30 y 31 y la falta de espada.
- Pasaron seis pruebas nativas tanto en el proyecto como en una reconstrucción aislada. tests/comparar.py confirmó la igualdad de los archivos de Windows x64 y WebAssembly por SHA-256. Los perfiles y textos de encuentros añadidos después de iniciar la prueba aislada aún no intervienen en la compilación.
- Pasaron las nueve pruebas de navegador en serie tras compilar la web (puente, taberna, circo, mapa, pueblo, audio, bosque, tienda y web). La repetición de taberna resolvió el tiempo de espera al recargar durante la compilación.
- tests/puente.py parte de un guardado preparado en el mapa con el inventario necesario. Verifica el peaje, la clase y la recarga en Chromium. tests/editor.py pasó con los trece guiones sobre copias temporales, incluida la edición independiente de la respuesta del granjero.
- [Trazabilidad](research/cobertura.csv) de 1.649 bloques con 194 vínculos parciales y 1.455 sin revisar. Las comprobaciones de puente, rivales y duelos validaron 53 y 104 intervenciones del puente y la escuela, seis perfiles, 68 intervenciones de esgrima y 32 asociaciones de insultos y respuestas. Queda por resolver el ataque 33.

La clase enseña dos parejas de frases. Las reglas de aprendizaje y puntuación tienen pruebas unitarias, pero aún faltan los encuentros en el mapa, el combate interactivo y el desafío a la maestra. Faltan también el corte a la sala 76, gestos, efectos y ajustes de tiempo. El umbral de pago procede del guion y queda por contrastar con el juego original. Siguen pendientes la progresión completa, la edición de salas y la validación en macOS y Linux.

## Hito 8 · Prueba del tesoro

La [versión 0.8.0](dist/nativo/) permite pasar bajo el reloj a la calle alta, comprar la pala y la espada, excavar en la X y presentar la camiseta a los tres piratas del bar. El guardado ISLA 7 conserva las compras y la recompensa y acepta versiones 1 a 6. [Guía paso a paso](docs/motor.md).

- En tests/pueblo.cpp el jugador parte del mirador, gana 478 en el circo, paga 100 por el mapa y 75 por la pala. Intenta salir sin pagar, devuelve el artículo, lo recoge de nuevo y lo compra. Llega al claro, recibe la camiseta, intenta repetir la excavación y regresa al bar. La prueba comprueba que la conversación cambia el estado del tesoro de conseguido a aceptado y que se mantiene al guardar y cargar.
- Pasaron seis pruebas nativas en el proyecto y en una copia aislada. tests/comparar.py verificó los SHA-256 de los archivos de los dos paquetes. La compilación aislada se hizo antes de crear game/duelos.json, un archivo que todavía no utiliza el motor.
- En navegador pasaron tienda, bosque, web, pueblo, taberna, circo, mapa y audio. Se repitió tienda tras ajustar la oclusión del agujero y conectar la prueba con el bar. tests/tienda.py prepara el saldo inicial en la calle alta y traslada la partida al claro tras la compra. Comprueba el cobro y la obtención de la camiseta, sin sustituir el recorrido nativo. También pasó tests/editor.py.
- [Trazabilidad](research/cobertura.csv) de 1.649 bloques con 166 vínculos parciales y 1.483 sin revisar. Los diálogos de los duelos están extraídos pero no son jugables.

Falta completar las demás ramas del tendero, sus ausencias, la devolución animada, efectos y tiempos de excavación, y las otras salidas de la calle alta. Quedan pendientes las pruebas de esgrima y robo, la progresión posterior y la validación en macOS y Linux.

## Hito 7 · Del cruce a la X

[Paquetes 0.7.0 de Windows y WebAssembly](dist/nativo/) y [recorrido](docs/motor.md). El bosque compone 20 escenarios con 47 salidas posibles. El mapa se puede consultar dentro del bosque. Se puede coger el pétalo, inspeccionar la raíz, mover el cartel del barranco, visitar el exterior de la casa y leer las pistas del claro. Las partidas ISLA 6 conservan estas decisiones y admiten las cinco versiones anteriores.

- Las seis pruebas de Windows pasaron en el proyecto y en la reconstrucción aislada. tests/comparar.py verificó los SHA-256 de los archivos de ambos paquetes. La compilación no necesitó MONKEY.EXE ni los guiones recuperados en src.
- tests/pueblo.cpp cubre el recorrido continuo desde el mirador, la compra del mapa, los veinte escenarios con desvíos, el regreso desde la X y la ruta del barranco. Verifica rutas entre las salidas visibles y guardado y carga. tests/bosque.py parte de una partida preparada con el mapa y comprueba la secuencia directa hasta la sala 64 en Chromium.
- Pasaron las siete pruebas web de bosque, arranque, taberna, circo, mapa, pueblo y audio. El editor local pasó tests/editor.py con nueve guiones. Los dos últimos son textos preparados para la tienda y la excavación. Aún no están conectados a la lógica de juego.
- [Inventario](research/cobertura.csv) de 1.649 bloques con 148 vínculos parciales y 1.501 sin revisar. Los diálogos preparados para la tienda no cuentan como lógica migrada.

Aún no se puede comprar la pala ni excavar. Faltan el guía, el encuentro con la maestra, el uso del pétalo, fauna, música y efectos del bosque, y afinar animaciones y oclusión. La navegación de 201 incorpora una conexión inferida, documentada en [investigación](research/README.md). La validación no cubre aún macOS y Linux.

## Hito 6 · El circo y el mapa del tesoro

La [versión 0.6.0](dist/nativo/) permite coger la cacerola, negociar con los hermanos, usarla como casco y cobrar una vez los 478 doblones. El ciudadano del pueblo vende el mapa por 100. El inventario permite volver a leer el pergamino. Las partidas ISLA 5 conservan las decisiones y admiten versiones anteriores. [Recorrido y controles](docs/motor.md).

- Las seis pruebas nativas pasaron en el proyecto y en la compilación aislada. tests/aislado.py reconstruyó ambos paquetes sin los archivos DOS ni src. tests/comparar.py confirmó la igualdad SHA-256 de cada archivo de los ZIP frente a la compilación normal.
- En Windows, tests/pueblo.cpp recorre desde el mirador hasta el mapa comprado sin inyectar una partida. Comprueba los rechazos, el objeto incorrecto, el pago único, la vuelta al pueblo, el saldo de 378, la segunda lectura y el rechazo de la compra sin fondos.
- En navegador pasaron web.py, mapa.py, pueblo.py, taberna.py, circo.py y audio_web.py. La prueba del circo parte de una partida preparada y cambia la posición para comprobar la venta. No acredita por sí sola el recorrido continuo. El editor pasó tests/editor.py con los seis guiones.
- [Trazabilidad](research/cobertura.csv) de 1.649 bloques. Hay 125 vínculos parciales con C++ y 1.524 pendientes de revisar. Ninguna de estas cifras mide el porcentaje jugable.
- El bosque tiene 20 configuraciones y 47 salidas registradas en game/rooms/bosque.json. La ruta del pergamino se verificó sobre los datos. El cruce del mapa aún no permite recorrerlo en el juego.

Faltan los efectos 61 y 62, afinar tiempos y gestos de los hermanos, completar la conversación sobre la lima y comprobar la fidelidad respecto al original. Siguen pendientes el resto de la aventura, el editor de escenas y la validación en macOS y Linux.

## Hito 5 · Conversaciones del bar y edición de textos

Los [paquetes 0.5.0](dist/nativo/) de Windows x64 y WebAssembly se reconstruyeron desde una copia aislada de las fuentes y los recursos. Los hashes SHA-256 de los archivos de ambos paquetes coinciden con los del proyecto. Las seis pruebas de Windows pasaron en ambos directorios.

- Las conversaciones con los tres jefes, Mancomb, Esteban, el vendedor y el perro tienen opciones y memoria en C++. Hay tres primeros planos y 228 entradas editables en game/dialogues/taberna.json. La partida ISLA 4 conserva las preguntas y los estados de las tres pruebas. Se mantiene la lectura de versiones 1 a 3.
- La prueba taberna recorre 402 estados de menú y 67 opciones distintas en los escenarios preparados. Incluye la primera visita, preguntas repetidas, la información compartida entre piratas, la música, el guardado y la restauración. Se inyectaron las tres recompensas sólo en la prueba de las respuestas de entrega. Aún no se pueden obtener jugando. Falta integrar los puzles, el inventario general, la entrega de objetos y la progresión posterior. Los tiempos, los coros y los gestos son aproximados.
- Pasaron en Chromium tests/taberna.py, tests/web.py, tests/pueblo.py, tests/mapa.py y tests/audio_web.py. El panel de opciones tras recargar coincidió píxel a píxel con el de la segunda visita y difería del de la primera. Se revisaron las capturas de los tres primeros planos.
- El [editor de diálogos](editor/README.md) edita cuatro guiones. tests/editor.py verificó escritura y respaldo con copias temporales y detectó una modificación concurrente. Se revisaron vistas de escritorio y móvil. Queda la edición visual de ramificaciones, habitaciones, animaciones, zonas, variables y puzles.
- El [registro](research/cobertura.csv) contiene 110 correspondencias parciales y 1.539 bloques pendientes de revisar. La aventura continúa incompleta. Siguen pendientes las otras plataformas, las comparaciones sistemáticas y las tareas del [plan](ROADMAP.md).

## Hito 4 · Bar, cocina y calle baja

Se han generado los paquetes 0.4.0 de Windows x64 y WebAssembly en dist/nativo. El juego sigue incompleto. Véanse [controles y compilación](docs/motor.md) y [evidencias de los guiones](research/README.md).

La compilación aislada de 0.4.0 superó también las cinco pruebas de Windows. Los archivos internos de ambos paquetes coincidieron por SHA-256 con los del proyecto. El proceso se ejecutó en una carpeta temporal sin los originales, src ni research. Se usaron el mismo SDK y la misma versión de SDL.

El [catálogo de textos](research/textos.json) contiene 4.437 entradas agrupadas por origen, entre ellas nombres de objetos, mensajes del sistema y diálogos. Las páginas se han separado para facilitar su revisión. El catálogo no determina qué opciones aparecen ni ejecuta conversaciones.

- El muelle da acceso al bar (28) y a la calle (35). La primera salida del bar activa una secuencia entre las salas 70 y 72. Las 17 intervenciones están en game/dialogues/barco.json. El bar y el barco utilizan las partituras 101 y 100.
- El cocinero se desplaza entre la cocina y las mesas. Cuando cruza la cortina, se puede entrar en la cocina (41). El inventario permite recoger tres objetos, usar carne o pescado en la olla y recuperar el estofado. El tablón permite apartar a la gaviota. El vuelo, las duraciones y los avisos del cocinero son aproximados.
- La calle incluye el arco del muelle, el reloj, el cartel, las luces, los personajes iniciales y cuatro puertas con destinos persistentes. Se han añadido partidas ISLA 3 con lectura de versiones anteriores.
- CTest en Windows superó mirador, costa, isla_mapa, pueblo y render. La prueba pueblo recorre desde el mirador hasta la cocina pasando por el mapa y el muelle. Verifica el aviso del cocinero, el acceso, la recogida, el estofado, el pescado, el regreso, las intervenciones del barco, la siguiente salida directa, las puertas y la memoria del reloj. Comprueba también que se conservan los estados serializados en varios puntos del recorrido.
- Pasaron tests/web.py, tests/mapa.py, tests/audio_web.py y tests/pueblo.py en Chromium. La prueba de pueblo carga posiciones de exploración prefijadas para verificar tramos individuales. Se revisaron las capturas de las dos mitades del bar, el barco, la cocina y ambos extremos de la calle. Las capturas todavía no tienen una comparación automática con el original.
- [Registro de bloques](research/cobertura.csv) con 1.649 entradas. Hay 95 relaciones parciales con código C++ y 1.554 bloques sin revisar en el registro. Ningún bloque se certifica como equivalente por la mera existencia del código.

Siguen pendientes las conversaciones de los piratas, el vendedor y el perro, los condimentos y demás objetos, el acceso a las salas 29 y 34, las variantes posteriores de las escenas y el resto de la aventura. El inventario actual es específico de la cocina. Faltan efectos de sonido, editor visual y validación nativa en Linux y macOS. Los hitos inferiores describen versiones anteriores.

## Hito 3 · Mapa, música y compilación aislada

En Chromium pasaron tests/web.py, tests/mapa.py y tests/audio_web.py. Tras descubrir el circo, guardar y recargar la página, la partida volvió a producir el mismo registro de estado en la sala 52, posición (215, 118).

- Desde el mirador (38) se accede al mapa (85). Hay rutas al mirador, al muelle (33), a la explanada (52) y a la costa (48). La cámara descubre el exterior del circo y cambia el nombre del destino. En la costa se puede examinar el cartel y subir y bajar del poste. El formato de guardado 2 conserva el descubrimiento y la posición en el poste y acepta partidas de la versión 1.
- Se han convertido 20 partituras con 10.557 notas a JSON y MIDI. Se reproducen tres en el juego mediante síntesis FM propia y SDL3. La tarjeta del capítulo sigue la duración de la pista 104. El tempo y el timbre son aproximados. Faltan los demás efectos de sonido.
- Las cuatro pruebas CTest de Windows x64 pasaron en el proyecto y en la copia aislada. La prueba isla cubre las cuatro rutas, cámara, observaciones, poste y guardado. La prueba de audio en Chromium midió picos de 0,151, cero y 0,207 al reproducir, silenciar y reanudar.
- Los paquetes 0.3.0 de Windows x64 y web se reconstruyeron sin MONKEY, src, research, DOSBox ni ScummVM. Con la misma cadena de herramientas, `python tests/comparar.py` verificó igualdad SHA-256 de cada archivo de los paquetes normales y aislados. Se excluyen fechas y metadatos del contenedor ZIP. Registros en build/verificacion. Ver [instrucciones](docs/motor.md).

Faltan el interior del circo, el cruce por cable, los encuentros del mapa, las salidas del muelle a 28 y 35 y la mayor parte del juego. Tampoco se ha completado el editor, la validación de fidelidad ni las pruebas en Linux y macOS. Los hitos inferiores describen versiones anteriores.

## Hito 2 · Conversación y muelle

- La entrada se conecta con la tarjeta de la primera parte (96), el muelle (33) y el regreso al mirador (38). La tarjeta usa una duración provisional de 105 pasos porque el audio todavía no está implementado. El muelle incorpora cámara, velocidades distintas en el barranco, lectura del cartel y apertura y cierre de la puerta. Las salidas a 28, 35 y 85 se identifican como pendientes.
- El panel ofrece los doce verbos de SC_0022. Hay acciones específicas y respuestas genéricas, pero aún no se encadenan acciones de dos objetos. Se ha programado el saldo y el nombre de los doblones según OC_0497. Se comprueba con saldo simulado en la prueba de unidad. Queda conectar los intercambios reales de los puzles y el inventario general.
- La conversación del vigía usa frases procedentes de LS_0202 y condiciones en C++. Se ha reescrito la deformación del apellido de SC_0141 y se conservan las preguntas anteriores. El estado posterior al secuestro se prueba en aislamiento, pendiente de la progresión. El generador de números y los tiempos son aproximados.
- Se guarda una posición de exploración, orientación, saldo, marcas de conversación y puerta. No se convierte el formato de DOS. No se guardan secuencias en curso.
- CTest en Windows x64 superó mirador, costa y render. costa comprueba transición inicial, cámara, cartel, puerta, regreso, opciones, memoria, dinero y serialización, incluido rechazo de datos no válidos. Chromium con tests/web.py mostró la conversación por teclado y ratón, avanzó al muelle y recuperó tras recargar el mismo encuadre y posición. La comparación cubre una región de 960 × 340 píxeles. La escritura a disco con SDL en el perfil de Windows no se ha probado aún.

Quedan pendientes las demás salas y la totalidad de la aventura, sonido, editor, plataformas adicionales, fidelidad y comprobación de compilación aislada. El motor sólo usa recursos de las tres escenas indicadas. Los datos de investigación no se enlazan al producto.

## Hito 1 · Entrada al mirador

El producto nuevo está separado del prototipo DOS. Las fuentes del motor viven en engine y la escena en game/rooms/mirador.hpp. CMake genera recursos.hpp con tools/recursos.py a partir de datos abiertos. No invoca el ensamblador anterior, ejecutables del juego, emuladores ni otros motores. Se utilizan SDL3, el compilador de C++ y Python con Pillow.

### Pruebas ejecutadas

- Windows x64, Visual Studio 2022. CTest mirador recorre la presentación del vigía y Guybrush hasta la posición de las escaleras. Resultado actual de la prueba de lógica de la escena, 25 páginas y 2.034 pasos de simulación. También se prueba una ruta desde la derecha hasta el vigía. CTest render arranca el ejecutable real con SDL en modo de vídeo de prueba y presenta un fotograma.
- WebAssembly, Emscripten 4.0.10. tests/web.py abre Chromium, comprueba los recursos solicitados, genera capturas en build y prueba entrada con teclado y ratón. En la sesión observada se solicitaron únicamente /, /isla.js e /isla.wasm. Verificación visual de la escena de presentación en build/dialogue.png.
- research/analizar.py y research/dispatch.py extraen la imagen de programa y localizan 256 entradas de despacho. Los listados son parciales. Ver [evidencias](research/README.md).
- Migración inicial de 83 fichas de sala con 939 registros de objetos. 81 fondos, 606 imágenes de objetos, 83 paletas, 63 máscaras de fondo, 120 hojas de sprites con 3.052 celdas referenciadas y 4 tipografías. Se ha inspeccionado una muestra de los gráficos. El motor sólo integra los elementos necesarios para el mirador.

### Limitaciones al cierre del primer hito

La presentación del mirador es la primera secuencia reescrita. La última acción del guion LS_0203, activar el objeto de las escaleras, aún no abre la escena siguiente. Esc habilita exploración a pie en la sala actual. No hay un juego completo. Faltan, entre otros, verbos, conversación interactiva LS_0202, música, efectos, inventario, guardado, editor, demás salas y puzles. La cadencia, posición de los textos, escalado y animación son aproximados. No se ha certificado fidelidad fotograma a fotograma ni se han probado Mac o Linux con el motor propio. No se ha completado la decompilación ni la verificación de una compilación aislada desde un directorio limpio.

El material previo en web, dist y motor permanece separado como referencia. Las compilaciones nuevas se encuentran en build/isla-windows y build/isla-web. Ver [plan](ROADMAP.md).
