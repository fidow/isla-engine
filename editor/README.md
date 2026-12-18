# Editor de diálogos, salas, colores y animaciones

Ejecuta `python editor/servidor.py --abrir` desde la raíz con Python 3.12. En Windows puedes abrir **Editar diálogos.bat**. Si ya está en marcha, visita [el editor local](http://127.0.0.1:8139/). El servidor sólo escucha en la dirección local. Ciérralo con Ctrl+C en su consola.

1. Selecciona un guion y busca una clave o parte de una frase. La búsqueda ignora mayúsculas y acentos.
2. Selecciona la intervención y modifica sus páginas. Al situar el cursor en cada campo verás el texto sobre el fondo. El editor usa el atlas y las métricas de la fuente del juego. La previsualización aproxima la posición y no incluye la composición de actores. El fondo y la tinta sólo sirven para la vista previa.
3. Usa **Añadir página** para introducir una pausa. El editor conserva las claves de cada intervención y los actores de la cinemática. En las opciones de diálogo, la primera página es el rótulo que verá el jugador. Respeta las variables como `{apellido}` y `{pago}`.
4. Guarda con Ctrl+S o **Guardar cambios**. Cada operación modifica una intervención del archivo en game/dialogues o de game/duelos.json o game/creditos.json. Se conserva la versión previa en build/copias-dialogos con el nombre del archivo y su SHA-256. Si otra ventana cambió el guion, copia tu texto antes de recargar. **Restablecer** descarta la edición sin guardar.
5. [Recompila el juego](../docs/motor.md). El servidor del editor funciona por separado del juego. No se distribuye con el ejecutable.

Los guiones **Tienda** y **Excavación** alimentan el diálogo de compraventa y la secuencia del tesoro. La tienda también incluye textos recuperados de ramas pendientes, como la carta de crédito. Cambiar esas intervenciones no habilita su lógica.

**Duelos** permite cambiar por separado cada insulto y su respuesta, con una página por entrada. **Esgrima** contiene las conversaciones de los encuentros y la maestra. Conserva la variable `{victorias}`. Las frases de los viajeros se usan en el camino. **Carla** reúne las intervenciones de la residencia, la recompensa y la tripulación. Se previsualizan el exterior de la sala 61, el primer plano de la 62 con el cambio de expresión del objeto 723 y el duelo de la 44. Los textos de la visita del tendero y del reclutamiento solo se pueden previsualizar. La conversación inicial, los requisitos, el duelo y la recompensa ya se usan en la aventura.

Los guiones **Puente** y **Gimnasio** previsualizan el peaje, la casa y el interior de la escuela. Conserva `{saldo}` para mostrar el dinero del jugador. Dentro de una página puedes pulsar Intro para separar líneas. Una página nueva añade otra pausa. No dejes líneas vacías.

El guion **Bosque y tesoro** permite elegir entre los veinte fondos del bosque y el claro del tesoro. El editor monta las capas de `game/rooms/bosque.json` y aplica los colores de las flores de la sala 215. La vista del barranco muestra el paso cerrado. No simula el movimiento del cartel ni de los personajes.

En **Mansión**, elige la clave `notice` para previsualizar los ocho fragmentos del aviso sobre el jardín. La posición y la tinta de cada fragmento se definen en `game/rooms/caniches.json`. El aviso y los nombres de inventario ocupan una sola página. Comprueba también las frases del vestíbulo con el fondo de la sala 53.

En **Mansión · Despacho**, las órdenes se forman sumando fragmentos. Por ejemplo, en `useTool` selecciona el tercer campo para ver juntos el verbo, el objeto y el destino. Cada campo de `items` corresponde a un objeto distinto. Puedes cambiar los textos manteniendo la cantidad y el orden de los campos que utiliza la secuencia.

En **Cárcel y robo del ídolo** se muestran los fondos de la cárcel y del vestíbulo. Los campos conservan el orden y la cantidad de fragmentos de cada acción. Las frases de venta de menta se encuentran en **Tienda**, en las claves que empiezan por `mint`.

En **Encuentro con la gobernadora**, el fondo cambia entre el vestíbulo y el primer plano. Las explicaciones se agrupan por prefijo. Por ejemplo, `museum` es la elección, `museumCharge` la acusación, `museumAnswer` la réplica y `museumEcho` la pregunta posterior. La primera página de cada opción es su rótulo. El editor muestra la sonrisa durante la tercera ronda. Los parpadeos se reproducen en el juego.

La edición se limita al texto de las intervenciones existentes y a sus páginas. Para cambiar qué opciones aparecen aún hace falta modificar las condiciones C++. Las salas creadas en el editor tienen su propio sistema de conversaciones y reglas, descrito más abajo.

En **El muelle y el fondo del mar**, la vista cambia entre las salas 53, 83 y 42. Conserva el marcador `{texto_30}` en la pregunta del sheriff para que el nombre varíe. El texto de la nota de LeChuck está en `address`, `warning` y `signature`. El nombre del objeto está en `letter`.

El libro **El escondrijo de LeChuck** muestra el río y el camarote. En el libro de Carla, `abducted` abre la opción de conversación y `show` inicia la respuesta al entregar la nota.

El libro **El grog y Otis** permite preparar los textos de la taberna, la cocina y la cárcel. Al recompilar se aplican los textos del puzle, la promesa y la fuga.

Los libros **Tienda vudú y cruce** y **Meathook y la prueba de valor** editan la consulta, las visiones y el reclutamiento. La entrada `bothWays` usa el fondo del cable.

La prueba `python tests/editor.py` requiere Playwright con Chromium y trabaja sobre copias temporales. Comprueba los veintisiete guiones, relectura, respaldo, cambios simultáneos y anchura en móvil.

El libro de Stan permite editar sus 203 entradas sobre el fondo del astillero. La sala 59 utiliza el libro al recompilar. Aún faltan variantes de las respuestas. Conserva los marcadores numéricos al cambiar los precios.

El libro de la salida desde Mêlée contiene las respuestas a Otis y Carla, los tres folletos y la narración inicial del viaje. El libro de cubierta y camarote contiene la discusión de la tripulación, los objetos y el diario. Tras guardar, vuelve a compilar el juego para incorporar los cambios.

En **Cubierta y camarote**, busca `recipe`. El editor muestra las líneas sobre el pergamino completo de 320 × 200. Los tres espacios en blanco se conservan automáticamente. Comprueba que cada frase cabe en su línea antes de guardar. La posición del texto sigue el guion de la sala 84.

## Isla Mono

En el libro **Isla Mono**, elige una intervención para ver el fondo correspondiente. Puedes cambiar el fondo para previsualizar un memo en otra sala. La vista usa el escenario base, sin reproducir la acción ni los cambios de estado.

## Zonas de clic y puntos de llegada

El editor incluye 32 salas y 181 zonas. Para el sol del cauce (194) y el cuadro del camarote del capitán (301), **Interactuar sin caminar** mantiene al personaje en su sitio. Si se desactiva, ajusta también el punto de llegada a una zona transitable. En el camarote, cruzar a la izquierda de X 180 dispara la alarma.

La bodega permite editar también los barriles vacíos (98) y el segundo grupo de baúles (106). En el poblado, 957 y 959 a 962 son las cinco chozas que Guybrush puede examinar de cerca. La 963 es la elevada. Puedes ajustar su zona, destino y orientación. Al cambiar las coordenadas se conserva la identidad de cada choza en los guardados. En la calle principal se pueden ajustar seis accesos. En la iglesia se pueden desplazar las dos zonas de salida. Sus puntos de destino originales están fuera del fondo para que el personaje salga de la pantalla. El callejón de Mêlée permite editar la salida, el póster y el cartel. En Isla Mono puedes editar las playas, el claro, la grieta, el fuerte, el cauce, la charca, la terraza, la cima, el poblado, la choza, la explanada, los ídolos, el pasillo de las setas, el fondo del laberinto, el acantilado, la cubierta fantasma, las literas, la bodega de los fantasmas, el camarote del capitán, la bodega inferior y la sala del guardia. Por ejemplo, en **Terraza** selecciona el objeto 246 para cambiar el punto de llegada de los peldaños. Las tres playas secundarias comparten la sala 1. La posición de algunos recortes, como el de la nota de la terraza, se genera a partir del origen de la zona de clic. Conserva ese origen cuando solo quieras cambiar la anchura o la altura.

Abre [Salas](http://127.0.0.1:8139/salas) y elige una habitación y un objeto. En **Punto de llegada**, toca el suelo para indicar el destino de Guybrush. En **Zona de clic**, arrastra entre dos esquinas para delimitar el rectángulo interactivo. Los campos permiten ajustar un píxel cada vez. También se puede elegir la orientación inicial al llegar. Algunos guiones cambian la orientación durante la acción.

En **Objetos**, activa **Mostrar caminos** para superponer la geometría base. El motor ajusta el destino al camino accesible más próximo. Los destinos originales fuera de la imagen, como el de la escalera del mirador, se mantienen hasta cambiarlos.

### Modificar caminos en una sala

1. Abre [Salas](http://127.0.0.1:8139/salas), elige la sala y pulsa **Caminos**. Se indica si cada zona es un polígono, un triángulo, un tramo lineal o un punto. Las zonas inactivas aparecen con líneas discontinuas.
2. Elige una zona y arrastra uno de sus puntos amarillos. También puedes escribir las coordenadas X e Y bajo el fondo. Los vértices que coinciden en el mapa guardado se desplazan juntos. Puedes editar varias zonas antes de guardar.
3. Para añadir un camino, selecciona una zona que tenga la escala y profundidad que quieres heredar. Pulsa **Nueva zona** y marca dos esquinas opuestas de un rectángulo dentro del fondo. La zona se añade al final y queda activa. Ajusta las cuatro esquinas con **Mover vértices**. Hasta que guardes, los vértices de esta zona se mueven por separado.
4. Pulsa **Conexiones**. Selecciona una zona en la lista o pulsa su número en el mapa. Marca o desmarca las zonas contiguas para abrir o cerrar un paso en ambos sentidos. La línea turquesa indica un paso abierto y la línea discontinua indica uno cerrado. Puedes dejar zonas aisladas. Revisa las salidas antes de guardar. Las zonas nuevas empiezan sin conexiones. Los pasos se pueden editar cuando hay al menos dos zonas. En el laberinto, las piezas determinan las zonas y los pasos, así que las opciones de creación y conexión se ocultan.
5. Pulsa **Probar ruta** y marca dos puntos en el fondo. Los puntos blancos son tus clics. El origen ajustado aparece en turquesa y el destino en amarillo. El editor muestra las zonas atravesadas. La barra de tiempo permite comprobar cómo cambia el tamaño del personaje y qué partes tapa el decorado en salas con máscaras propias. Un tercer clic inicia otra prueba.
6. **Restablecer** recupera todas las conexiones y la geometría de la sala desde el último guardado. **Guardar cambios** o Ctrl+S conserva los cambios en game/rooms y guarda una copia de la versión anterior en build/copias-dialogos. Recompila para jugar.

El editor mantiene la cantidad de vértices distintos de cada zona. Al modificar un polígono debe quedar convexo y conservar superficie. Las conexiones existentes no pueden quedar más separadas según la distancia de paso del motor. Estas restricciones se aplican al guardar y probar. Los vértices originales fuera de la imagen pueden conservar sus coordenadas. Cambiar conexiones recalcula las rutas por número de pasos. Los indicadores de bloqueo se conservan. La prueba representa el mapa base, sin los cambios de estado de la historia, las rutas especiales sobre cuadrícula ni las animaciones de los actores. El laberinto usa geometría adicional durante la partida.


Pulsa **Guardar cambios** o Ctrl+S y recompila. Si otra ventana cambió la sala se rechaza la edición. La copia anterior se conserva en `build/copias-dialogos/sala-NNNN-HASH.json`. La prueba `python tests/editor_salas.py` ejecuta la edición en un directorio temporal, comprueba los datos guardados y verifica que el generador los transforma en una definición C++.

### Laberinto

Para cambiar el orden de dibujo, selecciona una capa y pulsa **Atrasar** o **Adelantar**. Las capas del final de la lista se dibujan encima de las anteriores. Solo puedes cambiar el orden dentro de una misma pieza. Puedes mover la capa y cambiar el orden antes de guardar. **Restablecer** deshace ambas operaciones.

Para ver caminar al personaje, elige una pareja de piezas, abre **Caminos → Probar ruta** y marca origen y destino. La barra de tiempo permite revisar cada paso, con su posición y escala. **Pausar** detiene la reproducción y **Repetir** vuelve al inicio. Si tienes activada la reducción de movimiento, pulsa **Reproducir** para empezar. Puedes probar cambios de vértices sin guardarlos. La prueba usa el traje 1, los colores de su imagen y las zonas de la pareja actual. La prueba estática de rutas omite las máscaras y la iluminación dinámica del juego.

**Caminos → Simular cruce** añade el desplazamiento de la cámara y la sustitución de la pieza que queda atrás. Elige **Oeste 3 · Este 11**, marca el suelo junto al extremo izquierdo del mapa y pulsa **Paso inferior**. La franja amarilla del mapa indica qué parte se ve en la cámara. Al terminar, pulsa **Continuar desde aquí** para probar el siguiente cruce desde la nueva posición. La simulación no guarda ni reemplaza piezas en el archivo.

Para probar la guía, elige la pareja **Oeste 3 · Este 11**, activa **Navegante**, marca el origen cerca de (43, 114) y pulsa **Paso inferior**. Elige la puerta por la que llegaste en **Entrada**. El navegante descarta esa puerta si es móvil. La cueva fija 538 sigue disponible. El sorteo puede repetir intentos, por lo que la semilla avanza también al descartar una opción. Por defecto se empieza sin guía ni entrada. **Dos registros** usa los valores decimales 2839797301 y 933883175 del motor. Cada registro admite de 1 a 4294967295 excepto 2147483648. Elige **Antiguo** para reproducir los recorridos con la semilla 7193. Al continuar se conservan el destino del navegante, la semilla actualizada y la fase de luz. Si la entrada pertenecía a la mitad retirada, el selector vuelve a **Sin entrada**. Las puertas 507 y 509 pertenecen al oeste. Las puertas 508, 510 y 538 pertenecen al este.

La cámara de los cruces requiere Pillow, incluido en las instrucciones de compilación. Aplica las máscaras y permite alternar **Luz de la cueva**. Las seis muestras muestran cómo cambia la paleta. Los fondos y piezas actuales no usan esos índices, por lo que la luz no cambia sus píxeles.

En **Laberinto · fondo** pulsa **Capas**. Elige una pareja de piezas, por ejemplo **Oeste 1 · Este 11**. Selecciona **Oeste 1 · Puerta 509** y arrástrala dentro del marco amarillo o introduce X e Y. El destino se desplaza junto con la puerta. Al guardar se actualiza una posición de `game/rooms/laberinto.json` y se conserva una copia anterior. El cambio se verá en todas las parejas que usan esa pieza después de recompilar.

Para añadir una imagen, selecciona una capa de la pieza que quieras editar. En **Nueva capa** elige una de las 48 imágenes disponibles. La vista previa muestra el resultado al final del orden de dibujo de esa pieza. Arrastra la imagen o escribe sus coordenadas y pulsa **Guardar cambios**. Para cancelar, pulsa **Restablecer**. **Retirar capa** pide confirmación y guarda al aceptar. El archivo de imagen sigue disponible. Se conserva al menos una capa por pieza. Las puertas 507 a 510 se pueden mover y reordenar, pero no añadir ni retirar. Al añadir un detalle interactivo, el editor comprueba que no aparezca repetido en las parejas compatibles.

Abre **Zonas transitables** y pasa el ratón o el foco de teclado por los números para localizar cada zona en el fondo. Pulsa para activar o desactivar y guarda. La zona 29 puede pertenecer a las dos mitades. La pareja conserva esa zona si cualquiera de las piezas la activa. Las zonas comunes 0, 1 y 3 se editan en el mapa base. El editor rechaza las zonas nuevas aisladas, las desconexiones entre zonas conservadas y las puertas que pierden su camino. La comprobación incluye las parejas que no se ven en pantalla. Usa **Caminos → Probar ruta** para comprobar el resultado guardado.

Para crear una pieza a partir de otra, selecciona una capa de la mitad que quieres copiar. Elige el grupo de destino y pulsa **Crear variante**. La nueva pieza queda seleccionada. Cambia la posición de una capa y pulsa **Guardar**. La copia conserva el lado, los objetos y las zonas de paso de la plantilla. Las posiciones de las capas son independientes y los vértices del mapa base siguen compartidos.

**Cambiar de grupo** modifica la pieza seleccionada y guarda el cambio al instante. Cada pieza se combina con todas las del lado opuesto de su grupo. Los grupos 0, 1 y 2 necesitan al menos dos piezas por lado para poder alternarlas. Guarda o deshaz cualquier desplazamiento pendiente antes de usar estos botones. Si una partida guardada utiliza una pareja que deja de ser compatible, tendrás que restaurar la combinación para cargarla.

En **Caminos** puedes probar la ruta de cada combinación. El mapa base conserva las 61 zonas. La vista de cada pareja activa solo las que corresponden a sus piezas y a los pasos fijos. Al guardar un vértice se comprueban las conexiones de todas las parejas disponibles. Las zonas activas y las rutas calculadas para la vista previa son temporales. En **Objetos** se editan los tres puntos fijos 538, 905 y 906.

## Regreso, desenlace y créditos

El selector incluye 33 apartados. **Callejón y sheriff** reúne los diálogos de la sala 32 y las llamadas desde la calle principal. **Astillero · objetos y barcos** agrupa los textos de los objetos y las descripciones de los barcos. Las conversaciones de Stan se mantienen en el apartado de Stan. **Regreso a Mêlée y boda** y **Desenlace y epílogo** conservan el número de páginas por intervención para respetar las referencias del juego. La previsualización usa el fondo de la escena sin reproducir sus actores ni el movimiento de cámara.

En **Créditos**, selecciona una de las 16 tarjetas y edita el texto de cada línea. Se muestran juntas sobre fondo negro con el color y la altura del juego. No introduzcas saltos de línea en los campos. Arrastra las líneas en la vista previa o elige una línea y ajusta **Altura Y** entre 0 y 199. El valor indica el inicio del texto en píxeles desde arriba. Cerca del borde inferior puede quedar recortado. Elige un color entre las 256 entradas de la paleta. Ajusta la duración de la tarjeta en fotogramas (30 por segundo). El juego añade 15 fotogramas de pausa antes de la siguiente. La última tarjeta reaparece después de la pausa y parpadea hasta salir. Restablecer recupera los últimos valores guardados. Los cambios se escriben en game/creditos.json. Guarda y recompila para ver los cambios en el juego.

En el editor de salas, la playa incluye el área de los plátanos caídos (278). Su zona de interacción puede solaparse con el primer plátano (273). El estado de la fruta determina cuál se activa. Cambiar la zona no mueve la imagen.

## Ramas del favor (0.54.0)

Abre [Ramas](http://127.0.0.1:8139/ramas). Esta pantalla controla la conversación principal del poblado. El saludo, las insistencias tras prometer ayuda y el intercambio del folleto siguen en la lógica de la sala. El panel derecho simula las decisiones y las intervenciones sin alterar la partida. El fondo es una referencia visual y el historial sitúa la frase más reciente arriba.

Para añadir una conversación secundaria sigue este recorrido.

1. Escribe un nombre nuevo, por ejemplo «Puerto», y pulsa **Crear menú**. Escribe una frase de Guybrush y una respuesta. Elige **Petición** en **Continuar en**.
2. Vuelve al menú **Inicio**. Pulsa **Añadir opción**, escribe una pregunta y una respuesta y elige **Puerto** como destino. Las flechas cambian el orden de las opciones.
3. En **Condiciones y memoria**, elige **Se cumple** en la fila **Barco perdido**. Marca **Recordar** junto a **Dinero** para que el personaje ya conozca ese tema al regresar a Petición.
4. En la prueba activa y desactiva **Barco perdido**. Comprueba que la pregunta aparece solo en una variante. Elige la pregunta, pasa por Puerto y comprueba que ya no se ofrece pedir dinero.
5. Pulsa **Comprobar ramas**. Guarda con Ctrl+S y recompila para jugar. Para descartar el ejemplo sin guardar, pulsa **Restablecer**.

Cada opción tiene un destino, una o más intervenciones y tres máscaras de bits. require exige hechos, exclude oculta la opción si se cumple cualquiera de sus hechos y mark recuerda hechos al elegir. Las referencias que empiezan por @ se resuelven desde playa.json. En @villageFavor:1 el índice cuenta desde cero. Si editas el texto en Ramas, la copia local sustituye la referencia para esa rama. En una intervención de varias páginas se separan las páginas conservando el hablante. Para cambiar el texto en todos sus usos compartidos, usa Diálogos.

El validador admite hasta 24 menús y 16 ramas por menú, con una a cuatro visibles en cada estado alcanzable. Debe ser posible llegar a la promesa en los dos escenarios del barco. Se comprueba cada regreso con memoria y se rechazan opciones inaccesibles, ciclos sin cambio y hechos contradictorios. Los límites de tamaño y las marcas de la partida son específicos de este diálogo. Las pruebas del recorrido original presuponen sus opciones y su orden. Si cambias la historia, actualiza esas expectativas.

El servidor guarda favor.json de forma atómica, conserva la versión anterior en build/copias-dialogos y rechaza escrituras si otra ventana cambió favor.json o playa.json. Ejecuta `python tests/editor_ramas.py` con Playwright y Chromium para probar el ejemplo en una copia temporal.

### Objetos examinables del laberinto

En **Capas** elige **Oeste 1 · Este 12** y selecciona **corazón 529**. La cruz turquesa indica el destino solicitado antes de ajustarlo al camino. Se desplaza al mover la capa. En cuatro posiciones se camina hacia el punto pulsado en lugar de usar un destino fijo. El panel lo indica al seleccionar la capa.

En **Diálogos** busca `mazeReactions` en el guion de la playa. Las primeras 25 páginas corresponden a respuestas consecutivas y la 26 se repite. Puedes editar cada respuesta sin cambiar su número. Las dos setas tienen entradas independientes, `mazeMushroomWest` y `mazeMushroomEast`.

## Crear y probar una sala

1. Abre [Salas](http://127.0.0.1:8139/salas), selecciona una plantilla y pulsa **+ Nueva sala**. Puedes partir de cualquiera de las 31 salas con caminos editables o de otra sala creada por ti.
2. Escribe el nombre y pulsa **Crear sala**. El editor crea un archivo en `game/rooms` con un número a partir de 1000. Puedes editar sus zonas y caminos sin cambiar la plantilla. El fondo se comparte y los guiones y las transiciones quedan fuera de la copia.
3. Guarda los cambios y [vuelve a compilar el juego](../README.md). Abre la nueva compilación y pulsa **F7** o el botón web **Salas · F7**, que aparece cuando hay salas nuevas compiladas.
4. Pulsa sobre el escenario para caminar. Usa las flechas izquierda y derecha o los botones inferiores para cambiar de sala. Vuelve a tu partida con **Esc**, **F7** o **Salir**.

### Usar tu propio fondo

En **Salas**, crea o abre una sala personalizada. Guarda los cambios pendientes. En **Fondo de la sala** elige **Subir PNG** y selecciona una imagen de las dimensiones indicadas. Por ejemplo, si usas el mirador como plantilla, prepara una imagen de 320 × 144 píxeles. La selección guarda el fondo al instante. Recompila para verlo en F7.

Se admite un PNG opaco de hasta 4 MiB, sin animación, de paleta, RGB o RGBA con hasta ocho bits por canal. El motor conserva los valores RGB sin reducir el número de colores. Elige sRGB para evitar diferencias entre navegadores con gestión de color y el dibujo directo del juego.

Las zonas de interacción, los caminos y los personajes se mantienen. Revisa sus posiciones sobre la nueva imagen. Los personajes y los textos siguen usando la paleta de la plantilla. Si importas un fondo, el personaje camina por delante del decorado hasta que pintes sus máscaras. **Restaurar fondo de plantilla** recupera también esas máscaras.

Al duplicar una sala, ambas usan inicialmente el mismo PNG. Puedes sustituir o restaurar el fondo de una sin cambiar la otra. El editor guarda los PNG en `assets/backgrounds/custom/` y conserva los anteriores para las copias de seguridad. Para actualizar una imagen editada, vuelve a subirla.

### Dibujar máscaras de profundidad

Para que el protagonista pase detrás de un árbol al caminar por un sendero y delante al acercarse, abre una sala con fondo propio y guarda los cambios pendientes.

1. Pulsa **Editar máscaras**. Selecciona **1 · Turquesa** y pinta el tronco con el pincel. Ajusta el tamaño entre 1 y 64 píxeles y el zoom entre 1× y 8×. Usa la goma para afinar el borde.
2. Elige la zona del sendero. Su contorno aparece en amarillo. Selecciona profundidad **1** para que el tronco tape al personaje. En la zona cercana selecciona **0 · Sin máscara**.
3. Si otra zona necesita una silueta diferente, pinta el plano **2 · Rosa** y asígnale profundidad **2**. Cada zona usa un único plano. Para ocultar dos objetos a la vez, píntalos en ese mismo plano.
4. Pulsa **Guardar máscaras**. Abre **Caminos → Probar ruta** y marca un origen y un destino. Usa el deslizador para revisar en qué momento cambia el plano. Recompila para jugar la sala con **F7**.

**Deshacer** recupera hasta 40 cambios antes de guardar. **Limpiar plano** vacía solo el seleccionado. Duplicar una sala copia las máscaras y las profundidades. Si reemplazas el PNG por uno diferente o restauras la plantilla, se eliminan las máscaras propias de esa sala. Los personajes colocados desde Animaciones aparecen en primer plano por defecto.

### Dar profundidad a un personaje

Guarda las máscaras y abre **Animaciones → Colocar animaciones en una sala**. Selecciona la sala y el personaje. En **Profundidad** elige **0 · Delante**, **1 · Turquesa** o **2 · Rosa**. El plano de un personaje colocado se mantiene aunque lo muevas a otra zona. El protagonista sigue la profundidad de cada zona del camino.

Arrastra al personaje desde cualquier píxel visible. Al pulsar sobre un hueco transparente o una parte tapada, el editor busca al personaje visible que hay detrás. La cruz del personaje seleccionado permite moverlo aun cuando la máscara lo tapa por completo. Si se solapan dos personajes, elige en la lista el que quieras mover. Pulsa **Guardar sala**, recompila y abre **F7**.

En las salas con máscaras propias, pulsa sobre una parte visible del personaje para hablar con él. Deja una parte accesible si necesitas su conversación para resolver un puzle. Al cambiar de fondo o restaurar la plantilla, los personajes conservan su posición y sus diálogos, y vuelven al primer plano.

### Crear un objeto interactivo

En una sala creada por ti, abre **Objetos** y pulsa **+ Nuevo objeto**. Escribe el nombre y arrastra sobre el fondo para dibujar la zona de clic. Elige **Punto de llegada** y pulsa donde deba situarse el personaje. Si activas **Interactuar sin caminar**, la acción será inmediata. Puedes elegir otra sala como destino.

Usa **Guardar cambios** o Ctrl+S para crear el objeto. **Restablecer** cancela la creación. Puedes cambiar el nombre más adelante o pulsar **Eliminar objeto** para quitar la zona y su salida. Esta última acción se guarda al confirmar. El editor conserva una copia previa en `build/copias-dialogos`.

El visor F7 da prioridad al objeto nuevo cuando dos zonas se solapan. El objeto define una zona sobre el fondo existente. Para añadir un dibujo independiente todavía hace falta editar los recursos gráficos. La entrada de la sala está protegida.

### Conectar dos salas nuevas

Crea las dos salas antes de configurar la puerta. En **Objetos**, elige una zona de interacción de la primera sala, por ejemplo «escaleras». En **Al interactuar, ir a**, selecciona la segunda sala y guarda. El punto de llegada de las escaleras indica hasta dónde caminar para salir. El punto de llegada de «Entrada» en la segunda sala indica dónde aparecer.

Para volver por otra puerta, configura también la salida de regreso. **Sin cambio de sala** elimina el enlace. Las copias nuevas empiezan sin enlaces. Recompila y prueba el recorrido con F7. Las conexiones quedan dentro del visor y todavía no enlazan con la historia.

### Probar una puerta con llave

Cada objeto de una sala nueva admite una regla. Las variables empiezan inactivas y se comparten entre todas las salas de F7. Para probarlo, crea dos salas y añade una **Llave** y un **Pasadizo** a la primera. En **Objetos**, marca **Usar regla de puzle** en cada uno y guarda cada cambio.

| Campo | Llave | Pasadizo |
|---|---|---|
| Exigir condición | `llave` | `llave` |
| Estado necesario | Inactivo | Activo |
| Si no se cumple | Ya tienes la llave | Falta la llave |
| Cambiar estado de | `llave` | `abierta` |
| Nuevo estado | Activo | Activo |
| Si se permite la acción | Llave recogida | Puerta abierta |
| Al interactuar, ir a | Sin cambio de sala | La segunda sala |

La regla se comprueba al llegar al objeto, o inmediatamente si activas **Interactuar sin caminar**. Un bloqueo impide tanto el cambio de variable como la salida. Si solo quieres mostrar una frase puedes dejar vacíos los dos nombres. Para consumir la llave, elige `llave` e **Inactivo** en el cambio del pasadizo. Desmarca la regla y guarda para eliminarla. Al duplicar una sala, las reglas se descartan igual que sus salidas.

Recompila y abre F7. Pulsa **I** o **Variables** para ver todos los nombres y su estado durante la prueba. Las flechas recorren las páginas del panel. Usa **Volver**, **I** o **Esc** para reanudar. Las flechas fuera del panel sirven para probar otras salas directamente y omiten las condiciones de sus puertas. Salir de F7 reinicia las variables. Estas pruebas no modifican tu partida.

## Animaciones

Al mirar a la izquierda se refleja la imagen respecto al píxel de apoyo del personaje. Los trajes 0047 y 0107 mantienen su orientación porque su archivo de animación activa `mirrorFlag`. Caminos y la cámara del laberinto aplican el mismo escalado por filas y columnas que el juego. Al reducir una figura pueden desaparecer detalles finos.

En el traje 0036, elige la acción 6 y la capa 6. Al avanzar al quinto paso, la capa 4 eleva dos píxeles la capa seleccionada. El marco sigue su posición visible. Arrastrar una celda modifica sus coordenadas locales X e Y. El desplazamiento heredado se calcula de nuevo en cada paso y se conserva al guardar. Puedes cambiar los valores `dx` y `dy` en el JSON del traje para mover las capas posteriores. Un `dx` positivo las desplaza a la derecha antes del reflejo y un `dy` positivo las sube.

Abre [Animaciones](http://127.0.0.1:8139/animaciones) y elige traje, acción y capa. El traje 0075 es Herman. La acción 9 corresponde a la marcha hacia la derecha. Pulsa **Reproducir** para ver la composición a seis pasos por segundo. **Repetir** afecta a la capa seleccionada.

1. Pulsa un paso de la secuencia para detener la reproducción. El marco amarillo delimita la imagen seleccionada. Usa **Duplicar**, las flechas y **Quitar** para ajustar el orden y la duración. Puedes cambiar la imagen de un paso pulsando otra en la biblioteca del traje.
2. Arrastra la imagen enmarcada o cambia los desplazamientos X e Y. La coordenada horizontal se invierte al mirar a la izquierda. Cada posición se comparte entre todos los pasos que reutilizan la imagen, incluso en otras acciones del mismo traje. Duplicar el paso conserva esa referencia.
3. **Restablecer** descarta los cambios de la sesión de edición actual. **Guardar cambios** o Ctrl+S guarda la secuencia, la repetición y los desplazamientos en `assets/animations/NNNN.json`. El servidor crea una copia en `build/copias-dialogos`. Si otra ventana guardó ese traje, vuelve a cargar antes de editarlo de nuevo.
4. Recompila para ver los cambios en las escenas que utilizan ese traje y esa acción. El PNG se conserva. Los trajes extraídos que todavía no usa el motor solo se pueden probar en el editor.

La lista incluye acciones y capas con imágenes editables. Conserva el orden de los controles de la pista y al menos una imagen. La vista usa los colores del PNG y compone el personaje sobre una cuadrícula. El juego puede sustituir la paleta, usar otra cadencia y superponer gestos o máscaras de profundidad. Puedes crear acciones y capas a partir de las imágenes disponibles. Los dibujos nuevos se preparan fuera del editor.

Ejecuta `python tests/editor_animaciones.py` para comprobar los controles y `python tests/animaciones.py` para verificar el guardado y la generación de C++. Ambas pruebas trabajan sobre copias temporales.

### Crear una acción y colocarla en una sala

1. En [Salas](http://127.0.0.1:8139/salas) selecciona el Mirador, pulsa **Nueva sala** y escribe un nombre. La copia no modifica el mirador de la historia.
2. En [Animaciones](http://127.0.0.1:8139/animaciones) elige el traje 0075 y selecciona el primer paso de la marcha a la derecha. **Nueva pista** propone una pose libre. Elige la orientación y una capa. **Crear y guardar** añade una pista con la imagen seleccionada. No sustituye una pista ocupada.
3. Pulsa **Duplicar** y elige otra imagen para el segundo paso. Activa **Repetir**, prueba el resultado y pulsa **Guardar cambios**. Para superponer otra capa, vuelve a pulsar **Nueva pista**, introduce la misma pose y orientación y elige otro número de capa. Las capas superiores se dibujan encima de las inferiores.
4. Abre **Colocar animaciones en una sala**, elige la sala creada y pulsa **Añadir a la sala**. Arrastra la cruz situada a los pies del personaje o cambia X e Y. Para cambiar el traje o la acción de alguien que ya esté en la sala, elígelo en la lista, selecciona el nuevo traje y la acción arriba y pulsa **Usar acción actual**.
5. Pulsa **Guardar sala**. Puedes colocar hasta 32 personajes por sala. El botón **Retirar** afecta al borrador de la sala. **Restablecer sala** recupera las posiciones guardadas. Si acabas de crear una sala en otra pestaña, vuelve a cargar el editor de animaciones para actualizar la lista.
6. Para que un personaje responda, selecciónalo y activa la conversación. Escribe su nombre, un saludo y hasta 24 preguntas con sus respuestas. Pulsa **Guardar sala** de nuevo.
7. Recompila el juego y pulsa **F7**. Pulsa sobre el personaje para acercarte. Avanza con un clic, Intro o Espacio. Elige una pregunta con el ratón o con las teclas 1 a 3. La tecla 4 termina la conversación desde el menú. Si solo hay saludo, basta un clic para terminar.
8. **Esc** cancela la conversación o el acercamiento. Pulsa **Esc** otra vez para volver a la partida. Los personajes se animan en su posición detrás del protagonista y todavía carecen de colisiones y rutas propias.

Las acciones se numeran multiplicando la pose por cuatro y sumando la orientación. Por ejemplo, la pose 40 hacia la derecha crea la acción 161. El editor permite poses de 1 a 255 y capas de 0 a 15. Las posiciones se guardan en la lista `actors` del JSON de la sala personalizada y las pistas en el JSON del traje. Editar el traje puede afectar a otras salas que lo utilicen.

### Combinar condiciones en objetos y preguntas

En **Salas**, selecciona un objeto de tu sala. En **Animaciones**, abre una pregunta del personaje. Activa la regla de puzle, escribe la primera variable y pulsa **Añadir condición**. Puedes comprobar hasta ocho variables distintas, cada una activa o inactiva. El selector permite exigir todas o aceptar cualquiera.

Para crear un cofre con dos requisitos y un bloqueo, configura lo siguiente.

| Variable | Estado necesario | Cómo probarlo |
|---|---|---|
| `llave` | Activo | Haz que una respuesta del personaje active la variable. |
| `pista` | Activo | Actívala al leer una nota. |
| `sellado` | Inactivo | Usa otra acción para sellar el cofre. |

Elige **Cada una de las condiciones**, escribe un mensaje de bloqueo y activa `abierta` al abrir el cofre. Para ofrecer una pregunta a quien haya abierto el cofre o tenga permiso, exige `abierta` y `permiso` activas y elige **Cualquiera de las condiciones** en la pregunta.

Guarda, recompila y abre **F7**. Con **I** puedes comprobar las variables, incluso las que solo se consultan. Las variables empiezan inactivas. Si quitas la última condición adicional, la regla se guarda en el formato de una sola condición.

Cada regla admite un solo grupo y un cambio de variable. Para combinar grupos, guarda un resultado intermedio con una acción. Las reglas se aplican a las salas creadas en el editor. Las condiciones de la historia siguen en C++.

### Crear ramas de conversación

En **Animaciones**, las preguntas se agrupan por **Tema**. Emplea nombres cortos como `pistas`, con un máximo de 24 caracteres. Empieza por una letra minúscula sin acento y usa solo letras minúsculas sin acentos, números y guiones bajos. Si el tema está vacío, el editor usa `inicio`. Cada conversación comienza en ese tema.

| Pregunta | Tema | Después de responder |
|---|---|---|
| Necesito una pista. | `inicio` | `pistas` |
| ¿Dónde está el pasadizo? | `pistas` | Dejar vacío |
| Hablemos de otra cosa. | `pistas` | `inicio` |
| Gracias. Hasta luego. | `pistas` | `fin` |

Deja **Después de responder** vacío para mantener el tema y la página actual, si sigue disponible. Escribe el nombre de otro tema para ir a su primera página o `fin` para despedirte. El cambio de tema sucede al avanzar desde la respuesta. **Subir** y **Bajar** mueven la pregunta junto con su respuesta, su regla y su destino.

Cada personaje admite 24 preguntas en total. F7 agrupa las preguntas visibles de tres en tres. Pulsa las flechas izquierda y derecha o toca **Anterior** y **Siguiente** para recorrer las páginas. Las teclas **1**, **2** y **3** eligen la fila de la página actual. **4** termina desde cualquier página. Durante la conversación las flechas no cambian de sala.

El editor permite volver a temas anteriores y rechaza destinos inexistentes y temas sin camino desde `inicio`. Esta comprobación ignora las condiciones de las preguntas, que pueden depender de acciones en otras salas. Prueba las ramas en F7 con las variables activadas y desactivadas.

### Entregar un objeto a un personaje

En **Animaciones**, abre una sala propia y elige un personaje con las acciones 40 y 41 de la pose 10. El traje `0001` sirve para probarlo. Añade dos preguntas y escribe las respuestas.

| Pregunta | Entregar objeto | Condición | Cambio al responder |
|---|---|---|---|
| ¿Me prestas la llave? | Dejar vacío | `llave` inactiva | Activar `llave` |
| Te devuelvo la llave. | `llave` | Ninguna | Activar `abierta` |

Guarda y recompila. Pulsa **F7**, habla con el personaje y pide la llave. Cuando la tengas, aparecerá la segunda opción. Al avanzar, ambos personajes se miran, hacen el gesto de entrega y el receptor se queda con el objeto. **I** pausa la escena y muestra el nombre del propietario junto a `llave`. Al responder se activa `abierta`, que puedes usar para desbloquear una puerta.

Si pulsas **Esc** antes de que el receptor tome el objeto, se cancela la entrega. Si ya lo ha recibido, se conserva la entrega y se aplica el cambio de la respuesta al cerrar.

El campo **Entregar objeto** usa el nombre de una variable del puzle. La entrega exige que esté activa y la desactiva al cambiar de manos. El cambio adicional de la respuesta debe usar otra variable. Si vuelves a activar `llave`, el objeto vuelve al jugador. El propietario se conserva al cambiar de sala y se borra al salir de F7. Las reglas comprueban si el jugador posee el objeto. No distinguen entre dos receptores.

### Cambiar un puzle al conversar

En **Animaciones**, abre tu sala y selecciona un personaje con conversación. Dentro de cada pregunta puedes marcar **Usar regla de puzle**. La pregunta solo aparece si se cumple su condición. Si seleccionas un cambio, se aplica cuando el personaje empieza a responder. Cancelar con **Esc** mientras Guybrush formula la pregunta deja la variable intacta. Si ya no quedan preguntas visibles, la conversación termina al avanzar.

Para enlazar el diálogo con [el pasadizo](#probar-una-puerta-con-llave), añade estas dos opciones y escribe sus respuestas.

| Pregunta | Exigir condición | Estado necesario | Cambiar estado de | Nuevo estado |
|---|---|---|---|---|
| ¿Me prestas la llave? | `llave` | Inactivo | `llave` | Activo |
| Quiero devolver la llave. | `llave` | Activo | `llave` | Inactivo |

Guarda la sala y recompila. Pulsa **F7** y habla con el personaje. La única pregunta visible se elige con **1** en ambos casos. Pulsa **4** para terminar desde el menú y prueba la puerta. Puedes abrir el inspector con **I** durante el diálogo para comprobar cuándo cambia `llave`.

Las variables pertenecen a la sesión de F7. Puedes escribir el mismo nombre en varias salas. El editor sugiere los nombres de los objetos y conversaciones de la sala actual. Desmarcar la regla conserva la pregunta y la respuesta.

### Guybrush · Acciones imposibles

Selecciona este libro en el editor para cambiar las siete respuestas de `game/dialogues/respuestas.json`. La vista previa sitúa `parrot` en la casa de Meathook y `reach` en la playa. Las demás respuestas se muestran sobre la calle alta y se comparten entre varias salas. Guarda y recompila para verlas en el juego.

## Inicio histórico y prólogo

En **Inicio histórico · Sala 90**, selecciona `greetings` para cambiar los saludos o `enter` para editar el aviso. En `prompt` conserva las cuatro X al final. La vista previa las sustituye por 1234. En `reply` conserva `{spaces}`. Usa **Espacios de muestra** para ver las siete separaciones posibles sin modificar sus valores. La entrada `variants` contiene las alternativas que sortea el juego para la cadena 38. El motor actual no muestra esa cadena durante la partida.

En **Prólogo · Presentación**, selecciona una cartela y pulsa en el campo de la variante que quieras previsualizar. La imagen fija muestra la fuente, la tinta y la altura de la cartela en una pantalla de 320 × 200. Las entradas 07CF y 088D usan una línea inicial con un espacio. El editor conserva las variantes y los tiempos de cada tarjeta. Para cambiar el ritmo o la cantidad de tarjetas edita `game/dialogues/prologo.json`.

Pulsa **Guardar cambios** y recompila. En el juego usa F3 para recorrer el inicio histórico o F6 para ir al prólogo. La vista previa del editor no reproduce la música, los movimientos de las nubes ni los sorteos.

## Respuestas de objetos y conversaciones de Herman

En **Acciones · Respuestas y descripciones**, busca `barSleep` para cambiar la respuesta al intentar despertar a un pirata. `barListen` se usa al mirar al grupo y `barTalk` al hablarle. Las descripciones `kitchenPan`, `kitchenMeat` y `kitchenFish` se comparten entre la cocina, el inventario y el circo. Puedes añadir páginas y ver el fondo de la sala de origen.

`coinsOne`, `coinsMany` y `streetSquawk` tienen una sola página. Conserva `{saldo}` para mostrar el importe en plural y `{graznido}` para que el loro cambie dos letras cada vez. La vista previa muestra valores de ejemplo.

En **Isla Mono · Herman Toothrot** se pueden revisar las 108 entradas de la conversación. Las 11 marcadas como **Borrar texto** retiran la frase anterior en el juego. Quedan protegidas, igual que el número de páginas de cada intervención. Para probar una frase en otras salas puedes cambiar el fondo de la vista previa.

## Colores de sala

Desde **Salas**, abre **Colores** para editar el fondo compartido. También puedes abrir [el mirador](http://127.0.0.1:8139/colores#0038). Elige un índice del 0 al 15 en el lienzo o la primera paleta y pulsa el nuevo color en la segunda. Alterna VGA y Modo 4 para comparar el fondo fijo. Un punto amarillo indica una sustitución local. Quitarla en 0215 recupera el color heredado de 0058.

En [el claro 0215](http://127.0.0.1:8139/colores#0215) se dibujan las capas de `game/rooms/bosque.json` sobre el fondo 0058. Las flores se ven con las sustituciones de cada modo. Pulsa **EGA** para ver el tramado de dos puntos por píxel. Pulsa en el fondo para consultar cómo se alternan los colores entre filas. La tabla de cada sala está en `assets/ega.json`. Cada par hexadecimal representa las tintas izquierda y derecha de un índice de 0 a 255 en una fila par. En la fila siguiente se invierten. La vista EGA es de consulta y utiliza colores aproximados. El botón **Modo 4** permite explorar por separado las sustituciones condicionales de los guiones.

Activa **Simular la salida VGA de 6 bits por canal** para comparar la imagen con una aproximación de la salida de la tarjeta. Pulsa cualquier píxel para ver el índice, la tinta aplicada, el RGB del archivo y los tres niveles enviados al convertidor VGA (DAC), de 0 a 63. Los índices superiores a 15 se pueden consultar sin cambiar la selección editable. Esta opción solo afecta a la vista previa.

**Guardar cambios** actualiza `game/colores_modo4.json` y crea una copia de seguridad. Si otro editor ha guardado antes, conserva tus cambios aparte y recarga para aplicarlos sobre la revisión actual. Recompila para ver los cambios en el juego con F8 y C.
