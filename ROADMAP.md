# Plan del motor propio

## Alcance de 1.0.0

El objetivo es publicar el juego estable y completo con motor y lógica propios y editables. La lista se limita a ocho requisitos funcionales.

1. Rutas alternativas de puzles. Se verificaron los seis órdenes de reclutamiento con ambos finales.
2. Diálogos pendientes. Se recuperaron las preguntas de Otis y las ramas de financiación, visitas y ofertas de Stan.
3. Bloqueos de progreso y combinaciones de acciones. Se corrigió la carga al volver a Mêlée.
4. Guardado y restauración. Los recorridos comprueban cada guardado disponible. Con `--orden` se continúa desde la copia tras reunir la tripulación, obtener la cabeza y alcanzar el acantilado.
5. Generador aleatorio compartido. Los sorteos de partidas nuevas usan ScriptRandom. Cada escena conserva su estado. Se mantienen los algoritmos antiguos para leer partidas anteriores de la calle y las cuevas.
6. Inventario e interacciones. Se probaron ambos órdenes del pétalo y el caldero, la jarra con la manteca y el cajón ya abierto.
7. Validación de la candidata en Windows, macOS, Linux y WebAssembly.
8. Compilación limpia sin originales. Comprobada en Windows con las fuentes de 0.62.202. Repetir con la candidata.

Cuando se cumplan los ocho requisitos, actualizar el README y publicar la 1.0.0 con sus compilaciones. El editor, la fidelidad audiovisual exacta, los retoques de tiempos y la limpieza estética quedan fuera de la versión.

## Antecedentes y trabajo posterior


Objetivo íntegro en [docs/objetivo.md](docs/objetivo.md). Estado comprobable en [PROGRESS.md](PROGRESS.md).

El [cruce de vuelta en las cuevas](research/laberinto.md#cruce-de-vuelta) coincide con DOS en 118 casos con sustituciones controladas. Se han contrastado [56 sustituciones con sorteo](research/laberinto.md#sustitución-y-zona-29) y las 61 zonas tras cada cambio. Se han contrastado [112 cruces con la guía y el cambio de pieza](research/laberinto.md#la-guía-durante-el-cambio-de-pieza). Se cotejaron los [tiempos de 422 intentos](research/laberinto.md#cuándo-se-recoge-cada-intento). Se verificaron [256 entradas con y sin la cabeza](research/laberinto.md#la-primera-pista-al-entrar). Se compararon [128 entradas consecutivas con y sin recarga](research/laberinto.md#orientación-entre-entradas) y los [verbos de las puertas](research/laberinto.md#verbos-de-las-puertas). Se compararon [1.163 salidas durante la búsqueda](research/laberinto.md#salir-durante-la-búsqueda). Se comprobaron [212 desvíos sin cambiar de sala](research/laberinto.md#desviar-la-marcha-durante-la-búsqueda). El [inventario de sorteos](research/README.md#sorteos-de-los-guiones) identifica 333 llamadas. Se comparó la [animación de la adivina junto con los cuatro menús](docs/motor.md#visiones-de-la-tienda-vudú). También se compararon [840 ciclos en la casa de Meathook](docs/motor.md#reclutar-a-meathook). Se han cotejado las [alturas y poses de la trepa](research/mono.md#subida-al-árbol). Se han contrastado los [tiempos de entrega](research/mono.md#entrega-de-fruta) de los cinco plátanos. Quedan los giros y el acercamiento previo. Se han unido los [sorteos del mono y los saludos](research/mono.md#sorteos-de-la-isla) al generador del poblado y el laberinto. Queda contrastar el consumo entre salas y en otros guiones simultáneos.

La [compresión sin pérdida](docs/motor.md#compresión-sin-pérdida) cubre los píxeles de fondos, objetos, máscaras, personajes y fuentes. Queda medir el arranque en macOS y Linux con el nuevo bloque de gráficos.

La [cobertura de las partidas completas](docs/motor.md#cobertura-de-los-dos-recorridos) incluye las 47 conexiones del bosque y comprueba el fondo interior del gimnasio durante la clase. Las [58 entradas del laberinto](docs/motor.md#entradas-del-laberinto) cuentan con pruebas de primer movimiento. La [cueva 538](research/laberinto.md#selección-de-la-entrada-fija) ya puede ser destino al entrar por ella. Se consumen los intentos descartados al [elegir grupo, piezas y entrada](research/laberinto.md#sorteos-al-llegar-y-al-cambiar-de-mitad) y al buscar la salida en LS 206. La partida y el editor usan el algoritmo de dos registros del [ensayo aislado](research/laberinto.md#comprobación-del-banco-de-variables) con estado local para el laberinto. El [alcance al examinar detalles](research/laberinto.md#alcance-de-los-detalles) usa el máximo de ambos ejes tras proyectar el objeto sobre el suelo. La [prueba de salidas](research/laberinto.md#alcance-de-las-salidas) contrasta el umbral de ocho píxeles con la proyección original. La [reconstrucción de rutas](research/laberinto.md#reconstrucción-de-rutas) comprueba los primeros pasos de las 30 combinaciones. La [primera explicación](research/laberinto.md#primera-explicación-y-consulta-manual) espera hasta tener rumbo. La [entrega del destino](research/laberinto.md#entrega-de-la-salida-y-giro) y el giro usan el orden de entrada. Los [tres pasos del actor 11](research/laberinto.md#tres-ciclos-del-actor-11) se contrastan con DOS. La [reorientación después de andar](research/laberinto.md#reorientación-después-de-andar) se comprueba en dos órdenes de ejecución, incluido el último gesto de cada ciclo y los pasos breves durante el giro. La [búsqueda durante el cruce](research/laberinto.md#búsqueda-durante-el-cruce) se mide con cinco distribuciones de turnos. Los [perfiles del navegante](research/laberinto.md#perfiles-ocultos-por-la-roca) coinciden con la rutina VGA en 1.856 dibujos. La [cadencia del giro](research/laberinto.md#cadencia-del-giro) se coteja en las cuatro orientaciones. La [fase de la cabeza durante la marcha](research/laberinto.md#marcha-e-interrupciones-del-giro) se comprueba en 140 secuencias. La [marcha de Guybrush](research/laberinto.md#marcha-de-guybrush-en-las-catacumbas) se coteja en 140 trayectos. La [segunda orden de marcha](research/laberinto.md#segunda-orden-de-marcha) y la cámara se miden en 116 intentos. Queda medir la distribución real tras cambiar de mitad, el cruce de vuelta, los sorteos intercalados y las alternativas de conversación.

La [cámara del muelle](research/camara_actor.md#muelle) sigue al protagonista por franjas de ocho píxeles. La [marcha entre las 13 zonas](research/marcha_sala.md) se ha contrastado ciclo a ciclo. Se comprobaron los [cambios de destino del muelle](research/marcha_sala.md#última-zancada-e-interrupciones). El [dibujo del actor en VGA](research/marcha_sala.md#píxeles-y-profundidad) coincide con DOS en 277 rutas con cámara controlada. El [orden de los personajes](research/transeuntes.md#orden-de-dibujo) se aplica en el muelle y las dos calles. El [inicio y la retirada del texto](research/camara_actor.md#texto-durante-el-seguimiento) se han medido con la cámara de seguimiento. Queda revisar las superposiciones con texto, los barridos dirigidos y la cámara de las calles.

El regreso de la sala 83 a la 33 usa la [disolución por bloques](research/efecto_muelle.md). Falta medir su duración en DOS y revisar los demás tipos de transición.

Las salas nuevas de F7 admiten [fondos PNG propios](editor/README.md#usar-tu-propio-fondo). Se pueden [pintar dos planos](editor/README.md#dibujar-máscaras-de-profundidad) y asignar profundidades a los caminos. Los [actores colocados](editor/README.md#dar-profundidad-a-un-personaje) tienen su propio plano y F7 resuelve los clics sobre su parte visible. El editor permite arrastrarlos desde la silueta visible, comprobada a escala natural. Se comprobó la silueta del protagonista en Caminos a 255 escalas con y sin recorte. El editor permite comparar los fondos fijos. La [salida VGA](research/dac-vga.md) se verificó en los puertos para las 83 paletas. El [arranque y las tablas SP](research/ega.md) confirman los valores 14 y 19 para E y V. La [salida jugable EGA](docs/motor.md#salida-ega) usa las tablas SP en los fondos indexados. Se comprobaron los registros del modo 14 en la sala 48 y el claro 215. La [cadencia del cable](research/postes.md#reloj-de-la-sala-48) se midió en el despachador original. No se encontró una activación de la variante 4. Queda contrastar los colores con capturas DOS, revisar las variaciones de paleta durante las escenas y comprobar la iluminación al entrar.

En el saludo de Carla queda comparar en DOS las pausas, la iluminación y la vuelta a la conversación después del primer plano.

Para [SC 10](research/entrega.md) falta identificar una entrega ordinaria de la aventura que use la secuencia genérica y medir su cadencia. Las conversaciones de F7 ya permiten programarla.

En [SC 13](research/sc13.md) queda comprobar si alguna llamada indirecta activa el reinicio periódico del contador. Contrastar en DOS el uso cruzado de la cacerola y los doblones antes de reproducir sus tiempos.

En casa de Carla falta comparar con DOS los movimientos al leer la carta, la vuelta al exterior y la ruta para equipos sin disco duro.

En los retratos del bar queda contrastar la cadencia con DOS y aclarar si alguna ruta inicia LS 201 de la sala 82 o activa el objeto 897 de la sala 81.

En la [travesía](research/travesia.md) hay que comparar la nube, el sueño y el avistamiento con DOS. Queda extender la revisión de SC 18 y 19 a los modos 0 y 3 y a las secuencias anidadas.

En los cambios de sala queda por comprobar el estado de los verbos durante las secuencias que no usan `Coast::arrive` y el momento exacto del primer paso en el bosque.

En el [gimnasio](research/gimnasio.md) se han contrastado los [veinte intercambios](research/reloj_guiones.md#veinte-intercambios-con-la-máquina) de la máquina. El ensayo desde SC 2 conserva la tabla de ranuras durante nueve elecciones con SC 14. Incluye la oferta del pollo, el pago y el rechazo a mostrar la espada. Se han contrastado las teclas y alturas de [17 menús](research/reloj_guiones.md#teclas-y-filas-del-gimnasio). Los [límites del puntero](research/reloj_guiones.md#límites-de-los-verbos-de-texto) se han medido en el gimnasio, el puente y el circo. La respuesta de dos líneas del casco usa un rectángulo común. Se han contrastado los 46.080 puntos de [selección de los hermanos](research/circo.md#selección-de-los-hermanos) en la entrega. Queda por comparar el ritmo de la llamada con DOS y comprobar la respuesta al intentar el cierre de la puerta exterior al salir desde F8.

La [cárcel](research/carcel.md) conserva las tres antorchas al guardar. Falta comparar la duración audible del efecto 47 y la animación del traje de vertido con el original.

La [puerta interior](game/objects/puerta.hpp) está compartida por las dos tiendas. Falta comparar la duración del gesto y el efecto de sonido con la ejecución en DOS.

La [fuga de la choza](research/chozas.md) incluye la devolución del recoge-plátanos. Queda comparar la cadencia y los primeros planos de la salida de la aldea con la copia original.

El [claro del circo](research/claro.md) guarda las dos animaciones de los banderines. Queda medir la duración de los fotogramas y el orden de los sorteos frente a otros guiones en DOS.

El [cruce a la cocina](research/cortina.md) utiliza la zona 10 del bar. Falta comparar la proyección del destino y la velocidad de paso con la ejecución en DOS.

La [grieta](research/grieta.md) conserva la primera pregunta de la variante de vídeo 4. Queda comparar la conversión de colores del fondo VGA y los tiempos de escalada con el original.

Las [salidas del mapa, la receta y el primer plano de Meathook](research/meathook.md) conservan el contexto de la sala. Queda medir en DOS la cadencia del primer plano y contrastar las transiciones de entrada y salida de los dos documentos.

La [lista de seis objetos](research/inventario_seis.md) está disponible en el barco. Las recogidas a bordo ya se ordenan y desplazan la lista. La isla conserva la cronología de las recogidas nuevas. El desembarco conserva el orden del barco. Al embarcar se conservan la vista, el desplazamiento y el orden de recogida de los objetos de Mêlée que viajan. Quedan las respuestas de los destinos al usar la tinta en tierra.

En la [salida del agua](research/salida_agua.md) falta cotejar en DOS el ritmo de la escalada, la paleta al límite del aire y la variante sin disco fijo.

En el [inventario de la cocina](research/inventario_cocina.md) queda por comprobar si hay una orden que permita iniciar el uso del fuego con el pétalo desde la interfaz original.

En el [cañón del barco](research/canon-barco.md) falta cotejar en DOS la pose de la mecha al regresar a cubierta tras interrumpir el encendido y el instante del sonido durante el lanzamiento.

La [presentación musical](research/prologo.md) se puede reproducir con F6 y al arrancar con `--prologue`. Falta contrastar tiempos, máscaras, ajuste de líneas y síntesis con DOS. El [inicio histórico de la sala 90](research/sala90.md) está disponible con F3. Falta comparar la composición y duración de los mensajes, el resultado de la comparación de las cifras y la cadencia del sorteo de fondo con la copia aportada.

En el [poblado](research/aldea.md#entrada-desde-el-norte) se han cotejado las dos rutas de Guybrush desde el norte. La [bienvenida](research/aldea.md#la-bienvenida) ya comienza mientras Guybrush sigue caminando. Los [gestos de LS 215](research/aldea.md#gestos-después-de-la-promesa) comparten el generador del laberinto. Queda cotejar el giro inicial de los anfitriones y el reinicio de los gestos después de conversar.

En el [santuario](research/santuario.md) falta cotejar en DOS la duración de la pose 11 frente a los nueve ídolos y los tiempos de la respuesta del mono en la explanada.

En la [apertura de la cabeza de mono](research/oreja.md) queda medir en DOS la transición de la oreja a la explanada, la cadencia y el instante de retorno del control. Sigue pendiente determinar si alguna ruta llama al cierre LS 201.

En las [cartelas](research/cartelas.md) falta cotejar en DOS los saltos de línea y tiempos de las demás escenas y la transición del mapa al rótulo aéreo.

En la [travesía](research/travesia.md) falta cotejar en DOS la cadencia de la bandera, el ajuste de líneas y los efectos de transición.

En la [taberna](research/publicidad.md) queda comprobar la activación de la insignia del vendedor y los tiempos del anuncio en DOS. En los [retratos de Mancomb y Esteban](research/retratos.md) falta contrastar los tiempos de los gestos con DOS y verificar las interrupciones con Esc y los cambios de paleta de otros modos de vídeo.

En los [duelos](research/duelos.md) las listas, las réplicas, los movimientos y los cierres comparten los sorteos. La clase y el [barrido del muelle](research/efecto_muelle.md) también avanzan esos registros. La [prueba del reloj](research/reloj_guiones.md) confirma el vencimiento de las pausas de SC 62 y 97. En la [presentación](research/presentacion.md) se han separado las pausas de guion, el tiempo por carácter y las consultas de sonido. El control de velocidad conserva la página en curso y actúa sobre los siguientes mensajes automáticos. La [comparación de texto](research/presentacion.md#posición-y-dibujo-del-texto-de-los-actores) cubre el saludo, el cartel del muelle y el diálogo del vendedor. Queda contrastar el resto de conversaciones, medir en una partida DOS la espera al elegir una frase, contrastar las esperas de los viajeros y sincronizar las demás escenas.

En la [casa de Meathook](research/meathook.md) queda comprobar en DOS la persecución tras el insulto y si el jugador puede manejar la puerta interior antes de que intervenga LS 207.

En el [gimnasio](research/gimnasio.md) se muestra el primer plano del entrenador con las expresiones y el humo de la edición de disco duro. Queda comparar en DOS la posición al apartarse de la puerta y los límites del salto con Esc, medir la cadencia de la clase, comprobar los trajes superpuestos y verificar el tiempo entre el cierre de la puerta y la última frase.

En la [calle de la boda](research/boda.md) queda medir en DOS la cadencia del traje 101 y comparar los fotogramas de la desaparición del invitado.

En el [combate final](game/cinematics/desenlace.hpp) queda contrastar en DOS el instante en que LeChuck corta el intento de recoger el montón 927 y si alguna ruta permite alcanzarlo.

En la [presa](game/puzzles/charca.hpp) queda verificar la distancia de encendido, la sincronización de los efectos y las poses del golpe con la piedra.

En las [aves de SC 45](research/aves.md) falta cotejar en DOS el desplazamiento diagonal, la cadencia y el orden de los sorteos con los demás actores. En la salida de la presa quedan pendientes los cambios de paleta. Falta cotejar los tiempos del [catalejo y la lente](research/optica.md) con una captura de DOS y confirmar la pose de la cima.

En el [mapa de Isla Mono](game/rooms/archipielago.hpp) queda comparar en DOS la cadencia de la estela y la detección del cursor en los píxeles transparentes de los personajes. En los [buitres](research/buitres.md) falta medir en DOS la cadencia del aleteo, la escala y el orden de dibujo cuando se cruzan los dos actores.

En el [circo](research/circo.md) queda contrastar las áreas de selección de los hermanos y las demás acciones de inventario, medir en DOS la duración del disparo y la caída de LS 203, la aceleración de los catorce desplazamientos de LS 208 y comparar los gestos de los dos hermanos durante la discusión.

En el [barco fantasma](game/cinematics/brillo.hpp) queda medir en DOS la duración de las pausas de SC 73 y comprobar la salida del camarote. Falta comparar la mezcla y el ritmo de los ronquidos, los aleteos y los golpes de la bodega con la reproducción AdLib original.

En el [retrato de la gobernadora](game/cinematics/gobernadora.hpp) queda medir en DOS la transición de entrada, la duración de las frases y el tiempo que tarda SC 116 en retomar el diálogo al terminar LS 200.

En el [primer plano del navegante](game/dialogues/navegante.hpp) queda comparar con DOS el ritmo de la mirada y el momento de la entrega del collar.

En el [visor de salas](game/prueba_salas.hpp) quedan por añadir condiciones para las respuestas y efectos sobre el inventario de prueba.

En la [tienda](game/rooms/tienda.hpp) quedan por comparar con DOS la secuencia de ausencias, la velocidad de vuelta al mostrador y el solapamiento entre el saludo y las primeras órdenes.

La [excavación](research/cartelas.md#excavación-del-tesoro) usa los tiempos del guion para las cuatro panorámicas. El [traje de la pala](research/cartelas.md#capas-y-sonido-de-la-pala) se ha contrastado durante 269 ciclos. La [oclusión del agujero](research/cartelas.md#primer-plano-del-agujero) coincide con la referencia en los 360 ciclos con la zona visible. La [prueba de Escape](research/cartelas.md#escape-durante-la-excavación) cubre los cuatro barridos y las pulsaciones repetidas durante el cierre.

En el [bosque](game/rooms/luciernagas.hpp) faltan comparar las velocidades de las luciérnagas y la medida de distancia con DOS.

En el [camino del circo](game/rooms/isla.hpp) falta contrastar el efecto de la marca 16 de la zona 7 y el punto exacto de la parada con DOS.

En el [circo](research/circo.md) quedan por comparar con DOS la posición del eco y la animación de la cacerola. No se ha encontrado una llamada a LS 210.

En el [inventario de Stan](game/cinematics/zarpar.hpp) se distinguen los tres títulos y la entrega del folleto de navegación. Queda comparar las combinaciones con otros objetos en ambas partes de la aventura.

El [vuelo a la isla](research/vuelo_isla.md) ya enlaza el mar, el título musical y la playa en F8. Queda conectar la cubierta con la entrada en el mar y contrastar la cadencia con DOS.

Los [encuentros de Herman](research/herman.md) en la cima, la charca, la explanada, las tres playas y el fuerte comparten las preguntas y conservan el orden de las visitas. Queda activar la visita del fuerte por la vía normal y contrastar el movimiento y los gestos del personaje.

Los [reintentos](research/caidas.md) del final ya recorren cuatro salas. El reloj avanza durante las descripciones y la escala de los vuelos depende de la distancia restante. Falta comparar con DOS la velocidad a cada escala, la cámara y el tiempo de los rótulos.

En la [iglesia](research/iglesia.md) el invitado cruza mientras se ofrecen las cuatro respuestas. Se han recuperado las marchas de entrada y el cambio de plano tras la objeción. Falta comparar con DOS la cadencia del invitado, el giro del novio y la duración de su recorrido en el altar.

En el retrato final se han recuperado los cambios de paleta, los gestos ligados al diálogo y las zonas de respuesta. La música comienza con la réplica sobre el romanticismo y la capa 289 se mantiene durante la lectura de la última opción elegida. Falta comparar la mezcla y las colas de las notas al reanudar el bucle de los créditos.

Los fuegos del final distinguen los planos visibles de los que solo llevan sonido. Queda comparar con DOS los tiempos de cada figura y el volumen de los efectos 17 a 20 durante la conversación.

En la [celda de la rata](research/carcel.md) se distinguen el repelente y el grog. Las dos puertas recuperan la imagen de cerradura soldada al cerrarse. La jarra se consume al iniciar el vertido. Falta contrastar en DOS los giros y las distancias entre Otis y Guybrush en las dos despedidas.

La [secuencia del arenque](research/puente.md) reproduce las pausas de LS 204 y LS 205. El intervalo entre avisos y la respuesta al repelente se han cotejado con los discos. Queda comparar las capas de la cara, el ritmo del gesto y el tiempo visible del aviso con una captura de la edición original.

En el mapa de Mêlée se retiran los viajeros y se corta el tema al entrar en un encuentro. El rótulo de Guybrush reaparece al volver. Queda comparar con DOS la duración del gesto del tendero al salir por el fondo del bosque.

El [recorrido del tendero](game/rooms/seguimiento.hpp) atraviesa doce salas hasta la casa de Carla. El encuentro de SC 121 distingue dos conversaciones y conserva la visita en la partida. Al descubrir la casa se habilita el atajo 994 del mapa. El tendero puede retomar el último tramo y Guybrush recupera el control al volver al exterior. Falta comparar la cadencia y los giros durante el seguimiento con DOS.

En la taberna se han recuperado [los avisos del cocinero y sus rutas al señalar la puerta](research/cortina.md). Falta verificar si los dos temporizadores de salida se solapan en DOS. Quedan por contrastar la distancia que hace cambiar de ruta al cocinero y sus pausas al hablar con los piratas. Las nueve mesas ya distinguen los gestos de ida y vuelta de las posturas que se mantienen hasta el siguiente turno.

En la tienda vudú se han recuperado los destellos, la sincronización de la esfera con las profecías y las [esperas de la puerta y la música](research/puerta_vudu.md). Queda comparar la duración de cada pausa y el resultado de interrumpir la consulta antes y después de que reaparezca la vidente.

En la costa, la orden original se reanuda al [bajar del poste](research/postes.md). F8 permite probar la paleta de LS 200 del modo 14. Las [75 posiciones del traje 36](research/postes.md#movimiento-del-traje-36) se cotejan con la marcha de LS 203. Se comprobaron [las poses y las órdenes de sonido](research/postes.md#animación-y-sonidos). El motor y el editor aplican los [desplazamientos entre capas](research/postes.md#desplazamientos-entre-capas). El [escalado](research/escalado.md) se coteja con el dibujo original en memoria. El [recorte](research/escalado.md#recorte-y-máscaras) se contrasta con dos planos y texto. La [iluminación VGA](research/escalado.md#iluminación-vga) conserva los colores del traje 36 con las 16 máscaras ensayadas. La [cámara del laberinto](research/laberinto.md#reloj-de-la-cámara) avanza en 40 franjas con el ritmo medido en DOS. El [seguimiento automático](research/camara_actor.md) se cotejó en las salas 32 y 64. Se cotejaron las [órdenes del controlador de audio](research/audio_ad.md) para la polea y los demás efectos. Quedan las demás salas anchas y el contraste de la señal acústica.

En la [casa de Meathook](research/meathook.md) funcionan los doce verbos especiales y la retirada por el túnel. Falta comparar la posición exacta que inicia el retroceso de cámara y revisar las acciones propias de la puerta interior 477.

La [visita del sheriff a la cárcel](research/carcel.md) incluye las cuatro respuestas y la salida anticipada. Falta comparar con DOS las velocidades, el acercamiento a Guybrush y la animación de Otis al recuperar la mirilla.

Las [animaciones de los caniches](research/mansion.md) y las dos reacciones a la carne usan los intervalos del guion. Queda comparar fotograma a fotograma la composición de las capas y el ritmo de los ladridos con DOS.

En la mansión, los dos robos comparten los [efectos del despacho](research/despacho.md) y el movimiento de cámara. El segundo robo conserva la salida por la ventana al saltar la búsqueda. Falta comparar la duración de las intervenciones y las animaciones con la edición original y revisar las llamadas restantes de la sala 53.

En el astillero, las [luces de la puerta](research/astillero_luces.md) se pueden probar desde F8. Falta determinar si existe una llamada indirecta a LS 202 durante la aventura. También funcionan los cobros de la máquina de grog y la selección de banderines según la cámara. Los pasos 680 y 681 conectan los dos niveles. Falta contrastar con DOS la cadencia de los banderines y la prioridad de los clics donde coinciden el barco y los accesos.

En la sala 42 se aplican los cambios de paleta y la flotación del [final del contador de aire](research/aire.md). Falta confirmar en la ejecución original qué coordenada devuelve cada objeto al calcular la cuerda y comparar la cadencia con el original.

La sala 42 anima la superficie, los peces y las algas mientras se explora el fondo del mar. Queda comparar la velocidad de los giros y la superposición con el original, y comprobar la duración de las frases de los paseantes que llegan a los 90 segundos.

El [muelle](research/muelle.md) conserva el encuadre al volver del primer plano y permite embarcar desde la calle baja, el mapa y el mirador. El tema musical continúa hasta salir del muelle. Queda precisar la entrada musical durante la promesa y revisar los cambios del objeto 439 al entrar. Se pueden probar ambos sentidos de LS 200 en F8. No se ha identificado una llamada en el muelle durante la partida. La precarga de los transeúntes por sí sola no muestra que deban aparecer.

El cuadro y el sol admiten [interacción a distancia](research/distancia.md). Se identificaron los once objetos con la clase 8 inicial y se recuperó la franja de suelo de la cortina. Los [pasos del laberinto](research/laberinto.md#pasos-entre-mitades) responden al cursor. Se contrastaron el reloj, los cables y el reenvío de órdenes de la fachada. Falta comparar la orientación y los tiempos de las animaciones en el poste, los cambios dinámicos de clase y las demás combinaciones de Usar en SC 2.

La [bodega](research/bodega.md) permite recoger la cuerda y examinarla antes y después de guardarla. La cuerda permite instalar y reponer la mecha del cañón. Ya reproduce las dos animaciones de LS 200 y responde al abrir y mirar los barriles vacíos y los baúles oxidados. La reacción de entrada se puede probar con F8. Falta encontrar una activación de la marca 321 en la partida, contrastar en DOS los tiempos y la selección de efectos y revisar el reenvío del verbo Usar del vino. Revisar las respuestas pendientes con [el índice de verbos](research/respuestas.csv), comprobando por separado el acceso al objeto y la ejecución de cada acción.

El motor compone por reemplazo los planos locales de los objetos dibujados. Queda contrastar el orden de las capas en cada sala, comprobar los trajes especiales y validar con la ejecución original los 80 píxeles inferidos en cinco imágenes de la taberna y el fuerte. [Resultados gráficos](research/planos-vga.md).

La cabeza del navegante da su primera indicación, permite inspección sin diálogo y vuelve al inventario al salir. Queda comparar la animación al sacar y guardar el objeto, y verificar los tiempos de la búsqueda y los cambios de traje con la edición original. [Guiones y pruebas](research/collar.md#inspección-y-orientación-0600).

Los quince detalles del laberinto admiten Mirar. Falta comparar la distancia de interacción y los gestos en cada pieza con la edición original.

El pasillo y el laberinto ejecutan los ciclos de color. Queda comparar la cadencia con la edición VGA y revisar las paletas de los actores. [Análisis de los colores](research/laberinto.md#colores-y-regreso).

El editor permite duplicar piezas del laberinto, cambiar su grupo, mover, añadir y retirar capas y elegir zonas activas. También permite cambiar el orden de dibujo y ver al personaje recorrer la combinación antes de compilar. La simulación de cruces desplaza la cámara y cambia la pieza al cruzar. La cámara reproduce las máscaras, la guía del navegante y los ciclos de luz del motor. Al sustituir una mitad se descarta su entrada en el juego y en el editor. Queda comparar la cadencia con la edición DOS.

El editor permite cambiar los textos del desenlace y la duración, altura, color y texto de las tarjetas de créditos. El favor del poblado ya permite crear ramas y menús con condiciones desde la interfaz. Falta extenderlo a las demás conversaciones y permitir crear eventos de entrada en otras salas.

Las [chozas del poblado](research/chozas.md) conservan la memoria de las visitas. Queda comparar la cadencia de la puerta reforzada y los gestos de la choza elevada con la copia original.

El [favor del poblado](research/favor-aldea.md) admite las dos rutas de preguntas y el diálogo posterior. La despedida retira al grupo y la promesa activa los gestos de espera. La entrega del navegante incluye el primer plano y la pista condicional. Esc salta cada tramo por separado. Quedan por comparar los fundidos, el tiempo de las poses y la velocidad de la retirada de la entrega. Falta comparar las velocidades de marcha y la cámara, y recuperar la pérdida del barco durante una partida normal.

La iglesia de Mêlée se puede visitar en la primera parte. Falta comparar la cadencia de las luces y la música con la copia original. Ver [iglesia](research/iglesia-temprana.md).

El callejón ya tiene entrada, encuentro inicial y salida. Falta contrastar los gestos y la temporización con el original, y compartir el estado del sheriff con las variantes de la cárcel. Véase [callejón](research/callejon.md).

El regreso con Herman ya llega al muelle y cambia el epílogo. El barco se puede hundir desde la cima. Queda ajustar el movimiento en el acantilado y contrastar el hundimiento con DOS. Ver [evidencia](research/vuelta-melee.md).

La [prueba de recorrido](tests/recorrido.cpp) completa dos partidas desde el mirador hasta el desenlace, incluido [el disparo del Sea Monkey](research/canon-barco.md). La segunda variante invierte el orden del tesoro y la esgrima, recluta primero a Carla y vuelve con Herman tras hundir el barco. La [prueba de tripulaciones](tests/tripulaciones.py) cruza los seis órdenes de reclutamiento con ambos finales y comprueba la recarga tras cada incorporación. Las [indicaciones en pantalla](research/laberinto.md#lectura-de-las-pistas-en-pantalla) permiten resolver los dos recorridos actuales. La partida con Herman sigue [el perfil de la cabeza](research/laberinto.md#giro-del-navegante) sin pedir la explicación. El [cálculo de las cuatro direcciones](research/laberinto.md#dirección-en-las-curvas) coincide con el editor en los cruces probados. Se han verificado las dos poses verticales en la sala 39 con posiciones preparadas. Falta comparar la proyección y la duración del giro con DOS y seguir esas indicaciones verticales durante una partida completa. La roca de la cima ya hace caer la fruta. Falta comparar la amplitud de la sacudida, la trayectoria y el seguimiento del mono con el original. [Estado y pruebas](research/fruta-playa.md).

En la aldea queda medir frente al original cuánto dura cada intervención y qué frase se alcanza a leer antes de la salida al norte. Véase [el análisis de la fuga](research/aldea.md).

1. Investigación continua. Se extrajo la imagen DOS y el índice de despacho. Queda documentar las funciones, persistencia, sonido, eventos y temporización con pruebas.
2. Migración de recursos. Se han convertido 20 partituras AD, 70 efectos AD y 19 partituras alternativas RO del índice 0N. El motor ya sintetiza las voces y sus dos modulaciones por cambio. Hay referencias directas a 62 efectos distintos en las cabeceras de juego. Se verificaron 19.079 actualizaciones del controlador con los 70 efectos aislados. Reconstruir los demás eventos y su sincronización. Se midieron las [prioridades y la exclusión durante la música](research/audio_ad.md#prioridad-y-reloj-compartido). Queda verificar la forma de onda y el momento de entrada de cada señal. Calibrar la síntesis y comprobar las variantes para otras tarjetas. Revisar paletas, máscaras y animaciones. Migrar diálogos, objetos, inventario y conexiones condicionadas.
3. Mirador. La [presentación](research/presentacion.md) y el título de la primera parte admiten saltos independientes. Conversación, panel, moneda parcial, escaleras, camino al mapa y regreso implementados en C++. El [vigía](research/vigia.md) se ausenta tras las tres pruebas y recuerda si ya se le preguntó por la gobernadora. La [rutina del apellido](research/vigia.md#el-apellido-de-guybrush) se comparte con el sheriff y respeta las esperas y las interrupciones antes de la llamada. Las [cuatro caminatas de LS 203](research/presentacion.md#caminatas-de-la-introducción) conservan la zona de entrada hasta la pausa. El [cálculo de fronteras](research/presentacion.md#cruce-de-zonas) se comparte con la exploración V. La [proyección del clic](research/presentacion.md#clics-fuera-del-camino) se ha contrastado en todos los puntos del mirador. Se han contrastado los [cambios de destino](research/presentacion.md#interrupciones-de-la-marcha) al terminar cada ciclo. Se han contrastado los [giros de llegada](research/presentacion.md#giro-al-llegar) con y sin desplazamiento. Se han comparado las [interrupciones durante el giro](research/presentacion.md#órdenes-durante-un-giro). Se han medido las [dos entradas al mirador](research/presentacion.md#regreso-al-mirador). Queda contrastar las clases especiales, el seguimiento de cámara y los tiempos previos a la primera orden de marcha.
4. Escenas y juego completo. El [cartel del muelle](research/cartel.md) usa las cinco respuestas según la historia. Los [transeúntes](research/transeuntes.md) recorren las dos calles. Queda comparar las velocidades por zona, reproducir las pausas durante los diálogos y comparar los gestos del cocinero durante su relato. La negociación del collar permite las dos vías y conserva el progreso al salir del diálogo. La escotilla comunica con las literas y la bodega. Se puede obtener la pluma y la jarra de grog. El camarote del capitán, la bodega inferior y la sala del guardia permiten recuperar la raíz. La cubierta incluye la huida, la invisibilidad, el regreso y la música 111. La llegada a la playa, los cinco mapas, el encuentro con el mono, la grieta, la cuerda del fuerte, el cauce, la charca en dos estados, los peldaños, el rebote de la cima, la fuga de la choza y la navegación entre playas están disponibles desde F8. Falta conectar la progresión desde el barco, completar el inventario de la isla, la trayectoria exacta del mono entre mapas, las interacciones restantes de la terraza y la cima, las visitas posteriores al poblado, el encuentro con Herman en la explanada y el viaje alternativo con Herman y los destinos alternativos del reintento final, la rama de la tripulación y las variaciones de paleta del epílogo. Conectar las tres pruebas explicadas en el bar con los puzles, sus recompensas y los intercambios. Completar las conversaciones de la calle (35), el inventario y la cocina (41). La tienda vudú es la 29. La calle alta (34) da acceso a la tienda de la pala (30). El circo paga la actuación y el ciudadano vende el mapa. Las 20 variantes del bosque y el claro ya son transitables. Se puede comprar la pala, excavar y acreditar la prueba del tesoro. El peaje y la clase de Smirk ya funcionan. ISLA 9 conserva las frases y los resultados. Los duelos con los viajeros de la sala 49 ya permiten aprender, ganar y perder. Falta conservar la posición de los viajeros al cargar, ajustar las animaciones y sonidos y completar las ramas de conversación. La sala 61 conecta con la presentación de la 62 y el duelo de la 44. Al vencer se obtiene la camiseta 721 y los tres piratas reconocen la prueba. La calle alta conecta con el jardín 36 y el vestíbulo 53. El pétalo permite condimentar la carne directamente o mediante el [cocido picante](research/estofado.md) para pasar junto a los perros. El primer intento de robo LS_0210 ya incluye al sheriff, la caída, los cuatro objetos y el regreso por la planta superior. La cárcel 31, la compra de menta por un doblón, el intercambio del repelente por el pastel y la lima permiten obtener el ídolo en LS_0211. Las cinco explicaciones de LS_0212 y las tres rondas del primer plano de la sala 23 en SC_0116 ya se pueden jugar. La puerta 633 conecta con el muelle 83 y la escena submarina 42. Al subir se registra la prueba del robo. La versión 0.17.0 conecta los tres accesos con el secuestro, anima el barco y permite leer la nota 940. La versión 0.18.0 permite reclutar a Carla por conversación o nota y muestra el escondrijo de LeChuck al salir. El puzle del grog conecta el bar, el inventario, la cocina y la liberación de Otis o de la rata. La salida de la cárcel comparte SC 118 con la de Carla. Comparar las animaciones del [jarrón](research/jarron.md), la cadencia de los [vuelos de la gaviota](research/gaviota.md) y los tiempos del grog. La tienda vudú permite obtener el pollo y cruzar el cable. Meathook puede unirse a la tripulación y su salida consulta SC 118. Ajustar tiempos, poses, sonidos, diálogos y oclusión. La tienda permite ver la combinación tras el aviso de Stan, distraer al tendero, usar la manija, recoger la nota y tocar la campanilla. La sala 59 permite elegir barco, pedir financiación y regatear hasta adquirir el Mono del Mar. Quedan variantes de conversación, gestos, efectos, objetos y comprobación del precio de las luces. El mirador y el mapa activan el embarque, la travesía y la llegada al camarote. El entrepuente, la cocina, la bodega y el mástil están conectados. La caja de cereales conduce a la llave del armario y al pergamino. Completar las interacciones de la cubierta y la bodega, las conversaciones de la tripulación, el desembarco y el siguiente capítulo. Revisar movimientos, efectos, inventario y duración de las escenas de partida. Afinar la interacción submarina y los tiempos del muelle. Faltan las respuestas a hurtos y las variantes de las visitas repetidas del tendero. Completar la ruta con guía, la visita del tendero, el reclutamiento de Carla y los usos restantes del pétalo. Completar encuentros del mapa, efectos del circo y costa. Convertir los scripts en funciones legibles y mantener la trazabilidad de los 1.649 bloques. Incorporar inventario, puzles, estado persistente, cinemáticas, todas las rutas y el final.
5. Plataformas. Windows x64 y WebAssembly se han compilado y comparado en directorios aislados. Linux x64 compiló en Ubuntu 24.04 sobre WSL y el paquete arrancó con X11 virtual. Comprobar sonido, interacción en escritorio y reproducibilidad en Linux. Probar instalación limpia de dependencias y validar macOS Apple Silicon e Intel.
6. Validación. Comparar todos los apartados del objetivo con la copia original, documentar coberturas y probar partidas completas de comienzo a fin. No dar por terminada una fase basándose sólo en que compila.
