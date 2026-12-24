# El poblado y la choza

Véanse las [mediciones y limitaciones de esta revisión](fidelidad/isla.md#poblado). [La sonda de voces](fidelidad/isla.md#voces-y-rótulos-del-mapa) comprueba la altura de 14, los saltos de línea de la presentación y la fuga, el cerrojo, las intervenciones de Herman y el primer plano del navegante.

La [sonda de entregas](entregas_isla.py) comprueba [las ofertas a los grupos 972 y 310, la captura y la llave](fidelidad/isla.md#entregas-y-respuestas-de-inventario).

## Entrada desde el norte

OC 78 de la sala 6 lleva a la entrada 308 de la sala 25. El punto (569,104) se proyecta en (551,107). La marcha a (506,133) dura 27 ciclos. Con la bienvenida, LS 214 cede una vez en 0006 y en 003C cambia el destino a (437,136). Se alcanza en 34 ciclos contando el primero. El cambio de orden conserva la zona y la posición alcanzadas.

La prueba de viajes lee las instrucciones de los discos, aplica las órdenes a la rutina de marcha de DOS y coteja posición y orientación con el motor cada tres pasos. La prueba de C++ verifica también la interrupción de la entrada libre y que se abre la conversación al volver.

### La bienvenida

LS 214 cede una vez al inicio. En el paso 3 los anfitriones aparecen en la zona transitable a la altura 139. Las tres rutas duran 19 ciclos de marcha y terminan en el paso 60. La orientación inicial no cambia las coordenadas ni la duración en las doce combinaciones probadas. El primer encuentro parte de frente y los tres anfitriones giran hacia su destino. Se contrastaron 60 muestras de marcha y orientación.

En DOS se comprobó la marcha de cada personaje por separado. La [sonda](viajes.py) entrega el estado de marcha del portavoz al planificador 649C–64D7 y mantiene a Guybrush en movimiento. Se omiten las instrucciones de cámara y colocación, y se detiene la prueba al comenzar la impresión. LS 214 espera al actor 5 en 0043, lanza LS 213 en 0047 y este cede en 0005 y 0006. La primera frase empieza en el paso 66. Guybrush sigue andando hasta el 102. El motor calcula las rutas con RoomWalk y mantiene activa la del protagonista durante la conversación.

El regreso con la raíz usa SC 103 y se trata por separado.

### Gestos después de la promesa

LS 215 empieza por el actor 3 con la pose 4. Al terminar el gesto restablece la pose 5. Los actores 4 y 5 usan los pares 9/8 y 14/13. La primera iteración solo sortea la duración. Las siguientes eligen primero al actor entre 5, 4 y 3, con posibilidad de repetición. LS 215 recibe de 120 a 300 unidades de espera en múltiplos de 60. El planificador descuenta 6 por ciclo y reanuda el guion en el ciclo siguiente al cero. En el reloj de 30 Hz son 63, 93, 123 o 153 pasos.

La [sonda](gestos_aldea.py) ejecuta el guion de la sala 25, con los registros de azar inicializados por el ejecutable. Compara 1.200 ciclos desde el inicio de LS 215 con la escena de depuración del segundo folleto. No se simulan otros guiones simultáneos en DOS. El motor comparte los sorteos con el laberinto. El reinicio sigue las pausas de LS 213 y LS 216, de 18 y seis pasos. La concurrencia con guiones ajenos a la prueba queda fuera de esta medición.

El objeto 78 del mapa 6 lleva a la sala 25. Los objetos 300, 303, 308, 309 y 975 delimitan los elementos interactivos. Al recoger la fruta se suman dos unidades una sola vez. El paso de oeste a este dispara el encuentro. Véanse EN, LS200, LS202, LS204, LS209 y LS210 de la sala 25 y los guiones SC102 y SC99.

En LF_0025/RO/LS_0202.sc, 0094–0219, los nueve turnos de la primera visita corresponden a 5, 4, Guybrush, 5, 5, 4, 4, 5 y 5. Las pausas internas conservan el hablante. El campo pose de Dialogue identifica al hablante en esta sala. El cuarto argumento de say fija una duración explícita y se deja sin indicar para que el motor calcule la duración por longitud. El cálculo se contrastó con las nueve intervenciones y las ocho páginas de la fuga a la velocidad normal.

SC_0099.sc 0073–007F lanza LS_0210 en paralelo y espera a la cámara antes de hablar. LS_0210.sc 0049 detiene el diálogo al salir. En la reconstrucción el desplazamiento termina al llegar a x=264 (centro 424) y se descartan las páginas pendientes al pasar al norte. El barrido empieza en el paso 117 y termina en el 216. La salida en el paso 675 corta la sexta intervención. Este resultado compone las rutinas medidas por separado.

La lógica está en game/cinematics/aldea.hpp. La tercera respuesta lleva a la captura. Las otras ramas reproducen la espera y el traslado. Las visitas posteriores se estudian en [el favor](favor-aldea.md) y [Herman](herman.md). De LS 207 se midieron las pausas por separado.

En la sala 27, EN, LS200 y los objetos 294 y 313 a 321 sirven de referencia para la nota, la calavera, el suelo y el regreso al mapa. El bit 64 del registro de notas corresponde a la choza. La fuga por el suelo deja atrás el utensilio largo y conserva la fruta. El bloque VILLAGE de ISLA 23 registra la recogida, el paso por el oeste, los encuentros, las respuestas, la calavera, la abertura, el utensilio y la fuga.

Los textos se editan en game/dialogues/playa.json. tests/debug.cpp comprueba las respuestas y la persistencia. tests/aldea.py recorre en navegador la recogida, la captura, la apertura, la carga y la fuga. La ruta web usa F8. La llegada por el barco y la apertura de la presa se ejercitan en tests/recorrido.cpp.

## El mini-ídolo

OC972 llama a LS203 con el número del objeto. Antes de activar el bit 97, el 738 salta a LS205. La descripción procede de OC738 en la sala 69. Desde el hito 37 se puede recoger en la sala 69 o añadir mediante el inventario de pruebas. Los rechazos específicos distinguen fruta, calavera, camiseta y dinero. Las siete respuestas genéricas se eligen según el instante del clic. La interfaz abre directamente la selección de regalos. LS206 impide marcharse. La espera de LS204 continúa tras un rechazo.

LS205 detiene LS204, activa el bit 97, consume el objeto, utiliza las voces 5 y 3 y pone a 1 las puertas 303 y 314. Se usan ambas imágenes originales y los puntos de llegada de OC303 y OC314. El bloque opcional GIFT guarda la posesión y la entrega del mini-ídolo. Las partidas anteriores sin GIFT mantienen ambas marcas a cero. La ruta de salida por la puerta conserva el utensilio, a diferencia de la fuga por el suelo. Los intercambios posteriores se comprueban en [el favor](favor-aldea.md) y [Herman](herman.md). La coreografía de LS 205 durante la ofrenda se cubre funcionalmente.

### Ruta hasta el objeto 738

En el mapa este, OC64 de la sala 5 lleva a la sala 12 por el objeto 139, con destino (224, 136). OC160 de la sala 12 comprueba que el estado de 156 vale cero y coloca al protagonista en la sala 69 en (186, 120), con seguimiento de cámara. OC733 de la sala 69 regresa a la sala 12 por el objeto 160, hacia (790, 104). El trayecto incluye la explanada y sus condiciones de acceso. La llamada de SC1 que recoge el objeto directamente no demuestra la resolución de ese puzle.

La entrada por OC64, el cambio de plano y el retorno están implementados. En game/puzzles/explanada.hpp, LS204 activa el gesto y LS202 abre el paso con las capas 145, 146 y 147. Al soltar la nariz, LS203 invierte los fotogramas. Si el mono sigue al protagonista tras comer cinco plátanos, LS205 lo lleva al tótem y lo deja sujetando la nariz con el traje 74. El motor habilita entonces las áreas 9 a 12 y deja de mostrar al mono en los mapas. PLAZA conserva el resultado del puzle, la sujeción provisional y la primera lectura de la firma. La posición transitoria del mono al caminar se aproxima al cargar. Las pausas y las fases de imitación se detallan en [el santuario](fidelidad/isla.md#santuario-y-cabeza).

En la sala 69 OC738 permite examinar y recoger el mini-ídolo una sola vez. Los demás ídolos remiten a LS200, LS201 y LS202. El encuentro con Herman se prueba en tests/herman_plaza.py. La devolución en el poblado y la apertura se describen más abajo. Las pruebas están en tests/debug.cpp y tests/explanada.py.

## Herman y la llave

EN de la sala 25 comprueba la posesión de 321 al volver de la choza. LS218 pone al actor 7 en (521, 140), con traje 75, voz 14 y seis frases cuando la cámara llega a 352. [El guardado de las seis intervenciones](fidelidad/isla.md#voces-y-rótulos-del-mapa) conserva la línea y el contador en el campo opcional `VILLAGEVOICE`. Se han reconstruido la entrega mediante la opción de SC92 en 10B0 y la despedida de 11D1. SC93 consume el recogeplátanos y da la llave 277. SC94 dirige a Herman hacia la salida. El horario de los gestos y la salida se aproximan. El juego conserva a Herman disponible mientras el protagonista lleve el objeto en el poblado. Las ramas contrastadas se enumeran en [la visita](herman.md).

OC277 examina la llave o delega su uso. En la sala 69, OC744 activa SC91. El traje 78 tiene pistas visibles solo en dirección 2. La acción 11 conserva el cuerpo de la 10. Tras volver a (876, 80) en la sala 12 se dibujan las capas 151 a 156. El guardado HEAD conserva llave, boca abierta y primera visita a las setas. Las partidas anteriores no requieren este bloque.

OC138 lleva a 65 por OC731. LS202 y LS201 usan cinco tramos de 16 píxeles y el traje 35 para bajar y subir. LS203 acerca al personaje a las setas y reproduce su comentario una vez. El [ciclo de paleta de LS204 y la bifurcación de OC732](laberinto.md#colores-y-regreso) se comprueban en 0.58.0. La cobertura de las pruebas se reparte entre tests/debug.cpp y tests/llave.py.
