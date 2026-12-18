# Compilar y jugar con el motor independiente

## Excavación del tesoro

La secuencia de la sala 64 usa el reloj del motor para las pausas, los movimientos de cámara y los mensajes. Desde 0.62.162 el recorrido automático a la velocidad de lectura inicial dura 1.329 pasos desde la primera frase hasta recoger la camiseta. Los dos rótulos usan la fuente 4 y el resto de las frases usan la fuente 1. Escape omite la búsqueda y conserva el regreso y la entrega del objeto.

Desde 0.62.163 la pala sigue las marcas de sonido de `assets/animations/0043.json`. En el recurso original la excavación es silenciosa. Para añadir un golpe, inserta `"control120"` entre dos imágenes de una pista. El aviso se procesa al salir de la primera imagen, sin gastar un cuadro. Las acciones de excavación tienen asignado el efecto 59 y las de regreso el 60. La entrada `"counter"` deja la capa sin imagen durante un cuadro.

Desde 0.62.164 el borde del agujero se edita en las máscaras de los objetos 728 y 730 de la sala 64. La escena dibuja ambos objetos antes del personaje y aplica el primer plano mientras está dentro del agujero. Las bocas y las poses de la camiseta avanzan una imagen por ciclo. La boca se cierra al desaparecer la frase, un ciclo antes de reanudar el guion.

Desde 0.62.165, si la vista ya está centrada en el tesoro al pulsar Escape, el regreso a la partida tarda 18 ciclos, unos 1,8 segundos a velocidad normal. Si la cámara está desplazada, se añade una décima de segundo por cada franja de ocho píxeles. Pulsar Escape de nuevo durante el regreso conserva la animación en curso.

## Mensajes durante el seguimiento

Desde 0.62.161 la cámara del muelle, el callejón y el tesoro conserva durante tres pasos si se ha desplazado en el ciclo actual. Un cambio de franja cierra la página visible de la conversación general. La siguiente espera sin consumir tiempo hasta que se estabiliza la cámara. En los extremos se puede leer aunque continúe el seguimiento.

La etiqueta opcional `@SLIDE` después de `@FOLLOW` recuerda que el último ciclo desplazó la vista. Las partidas anteriores se cargan como si la última franja ya estuviese estable.

## Diálogos sobre los personajes

Desde 0.62.160, `Screen::actorSpeech` recibe la posición de los pies en la sala, el color y el margen superior de la vista. El mirador usa un margen de 16 píxeles en la presentación. La cámara se descuenta una sola vez. Las letras de la fuente 1 se pintan sin contorno añadido, con ocho píxeles entre líneas. La presentación usa el mismo ancho para calcular la duración y dibujar cada página.

El método se aplica también a las observaciones de Guybrush en el muelle y las calles de Mêlée, al diálogo del vendedor y a las intervenciones del cocinero sentado. Los mensajes con coordenadas de guion conservan sus posiciones.

## Orden de los personajes

El muelle y las dos calles de Mêlée usan [ActorOrder](../engine/graphics/actor_order.hpp) para decidir qué personaje queda delante al cruzarse. Se registra la coordenada vertical de los pies y el número de actor de cada participante. El [ensayo de ordenación](../research/transeuntes.md#orden-de-dibujo) incluye empates y el paso del tendero entre otros personajes. Cada traje sigue usando la máscara del escenario que le corresponde.

## Marcha por zonas

El mirador y el muelle comparten [RoomWalk](../engine/animation/room_walk.hpp). Al entrar, `reset` fija la zona inicial. La orden `go` proyecta la meta y prepara los tramos. Cada llamada a `step` avanza un paso de simulación. La velocidad se calcula con la escala de la zona activa, incluso si se cruza una frontera durante un mismo ciclo. La consulta `moving` incluye el giro final necesario para interactuar.

El [contraste de la sala 33](../research/marcha_sala.md) compara posición, orientación, fin de marcha y las capas del traje. El [último paso](../research/marcha_sala.md#última-zancada-e-interrupciones) conserva el fotograma del giro hasta que empieza el reposo. Las salas que todavía llaman a `Actor::step` directamente conservan su movimiento anterior.

Al dibujar el muelle se usa la zona activa de la ruta para elegir la escala y el [plano de profundidad](../research/marcha_sala.md#píxeles-y-profundidad). La partida conserva la zona y el destino en `@DOCKAREA` cuando la posición por sí sola daría un resultado diferente. Se admite la carga de partidas anteriores, que recuperan la zona más cercana.

## Cámara del muelle

En la sala 33 el fondo se desplaza en franjas de ocho píxeles. Al comenzar el seguimiento, la cámara intenta centrar a Guybrush hasta alcanzar su franja o el límite de la sala. El [estudio de la cámara](../research/camara_actor.md#muelle) detalla las restricciones temporales de cada entrada. Las partidas anteriores sin `@FOLLOW` recuperan el encuadre a partir de la posición del protagonista.

## Órdenes de inventario que se reenvían

Al combinar dos objetos que delegan siempre la acción Usar, el primer objeto la reenvía al segundo y cambia el orden de los argumentos. [OrderHistory](../game/objects/ordenes.hpp) cuenta las inversiones, conserva la pareja anterior y pide la respuesta genérica al superar tres. El contador solo interviene en las delegaciones mutuas de los siete objetos comprobados de Mêlée. Se puede ejecutar la prueba independiente con `ctest --test-dir build/isla-windows-x64 -C Release -R ordenes`.

El mismo archivo incluye `OrderReset`, una reproducción de SC 13 para probar el reinicio periódico. El juego original precarga el guion. No se ha identificado una llamada de inicio, así que las partidas normales no ejecutan el temporizador. [La comparación con DOS](../research/sc13.md) describe cómo probarlo de forma aislada y qué campos cambian.

## Escala por profundidad y movimiento del mirador

El campo `scale` de cada zona puede indicar una escala fija o seleccionar con el bit 15 una fila de `scaling`. Cada fila contiene la escala inicial, la altura inicial, la escala final y la altura final. El motor y el editor calculan el valor a la altura de los pies. La interpolación conserva los 16 bits bajos del producto con signo, divide truncando hacia cero, suma la escala inicial y limita el resultado entre 0 y 255. En la tabla del cable de la sala 48, la altura 180 da 0 y la 181 da 255 por el desbordamiento de la multiplicación. Son alturas de prueba fuera del fondo visible. Las filas con ambas alturas iguales quedan sin rellenar en DOS y ninguna zona original las usa.

En la introducción del mirador, cada tres pasos a 30 Hz se actualiza la marcha con la escala de la altura anterior al movimiento. El dibujo usa la altura resultante. Se conservan las fracciones dentro del tramo y se reinician al pasar al siguiente. En el editor se comparte el cálculo de escala, pero la vista previa general de rutas sigue utilizando su propio ritmo.

[La comparación de profundidad](../research/profundidad.py) lee los bloques SA y ejecuta DD5D–DDA1 de la copia de referencia. Contrasta las 200 alturas de cada una de las 42 tablas variables con C++ y Python. En el mirador se entregan los cuatro destinos de LS 203 al planificador de DOS con la tabla de la sala 38. El ensayo conserva la zona entre órdenes y registra cada tramo en C0BE. Compara los destinos intermedios y la posición del protagonista durante 216 pasos. La [primera parada](../research/presentacion.md#caminatas-de-la-introducción) conserva la zona de entrada aunque otra zona quede más cerca.

La introducción, la exploración con V y las visitas al mirador desde el mapa o el muelle usan [AreaPath](../engine/navigation/crossing.hpp) para decidir si se puede atravesar directamente un borde. [La proyección del destino](../research/presentacion.md#clics-fuera-del-camino) usa divisiones enteras y conserva la prioridad de las zonas en caso de empate. La prueba de [cruce de zonas](../research/presentacion.md#cruce-de-zonas) contrasta el cálculo aislado en 60 salas. Al [repetir el destino](../research/presentacion.md#interrupciones-de-la-marcha) se conserva el avance fraccionario y la animación. Al caminar hacia un objeto, el campo `facing` de la sala indica el [giro de llegada](../research/presentacion.md#giro-al-llegar). La interacción espera a que termine el giro. Una [nueva orden](../research/presentacion.md#órdenes-durante-un-giro) conserva los pasos transcurridos desde la última actualización de movimiento. Al [regresar al mirador](../research/presentacion.md#regreso-al-mirador) se entra mirando en la dirección opuesta a la del objeto de acceso. Las demás escenas conservan sus planificadores actuales.

```powershell
python -B research/profundidad.py build/isla-windows-x64/Release/prueba.exe
python -B research/fronteras.py build/isla-windows-x64/Release/prueba.exe
python -B research/destinos.py build/isla-windows-x64/Release/prueba.exe
python -B research/desvio.py build/isla-windows-x64/Release/prueba.exe
python -B research/giro_mirador.py build/isla-windows-x64/Release/prueba.exe
python -B research/interrumpir_giro.py build/isla-windows-x64/Release/prueba.exe
python -B research/entradas_mirador.py build/isla-windows-x64/Release/prueba_costa.exe
```

## Velocidad del texto

Usa **+** para leer más rápido o **−** para leer más despacio. La marca del indicador se desplaza entre diez posiciones, de izquierda a derecha. Cada sesión comienza en la séptima. El cambio se aplica a la siguiente página automática del mirador o de la cola de diálogos. Las secuencias con una duración explícita conservan sus tiempos. La preferencia se mantiene al reiniciar una partida con R o cargar otra durante la sesión. Al cerrar el programa o recargar la web vuelve al valor inicial.

## Compresión sin pérdida

Desde 0.62.104, `tools/recursos.py` reúne los índices de color de las imágenes y las máscaras. Las secuencias idénticas se almacenan una vez. Cada imagen mantiene por separado su tamaño, paleta y enlaces a los planos de profundidad. El módulo `zlib` de la biblioteca estándar de Python comprime los datos durante la compilación. Se mantienen los PNG de edición sin cambios.

Al iniciar el juego, [el lector C++20](../engine/core/inflate.hpp) reconstruye el bloque en memoria, comprueba los límites, la longitud y la suma Adler-32 antes de usarlo. La copia comprimida permanece en el binario. El ahorro corresponde al tamaño en disco y de descarga. En memoria se reservan además 15.734.986 bytes para los píxeles descomprimidos de esta edición. El juego no necesita instalar Python ni zlib.

Desde 0.62.132, la compilación Release usa `/O1` y optimización global durante el enlace en Windows con MSVC. La versión web usa `-Oz` al compilar y enlazar. Se reservan 4 MiB de pila en memoria para evitar un fallo al inicializar los recursos en Chromium. Estos ajustes reducen el tamaño del código sin modificar las imágenes, las paletas o el audio.

Para comprobar el descompresor, sus límites y el contenido de una compilación concreta se puede ejecutar desde la raíz

```powershell
python -B tests/compresion.py --header build/isla-windows-x64/recursos.hpp
```

La prueba compila un lector temporal y coteja sus resultados con Python. Admite también la cabecera de `build/isla-web`. En 0.62.104 las 1.427 imágenes usan 985 bloques únicos que ocupan 2.345.277 bytes en conjunto tras la compresión.

## Tamaño del ejecutable de Windows

La versión 0.62.102 ocupa 24.602.624 bytes sin comprimir. El ejecutable enlaza SDL3 estáticamente e incluye las matrices que genera `tools/recursos.py` a partir de las imágenes editables. La sección de código ocupa 5.056.512 bytes. La sección de datos de solo lectura contiene 19.227.136 bytes e incluye gráficos, tablas y constantes. En ella se localizaron al menos 14.953.824 bytes de píxeles sin comprimir al buscar las matrices de 4 KiB o más de `recursos.hpp`, contando cada intervalo una sola vez. La cabecera de C++ usa dígitos decimales y separadores que el compilador convierte en bytes.

Para comparar descargas, el ZIP de Windows de esa versión ocupa 5.382.706 bytes. En la copia DOS, el ejecutable y los archivos LEC y LFL suman 4.528.411 bytes, sin instaladores ni partidas guardadas.

## Transeúnte del muelle

Elige **F8 → Mêlée → 2**. Una vez en el muelle pulsa **F8 → I → 7 → F8**. La cámara encuadra el extremo derecho mientras pasa un transeúnte entre el bar y la calle. Repite el atajo para sortear el aspecto y el sentido de nuevo. Si abres la puerta antes de la prueba, seguirá abierta cuando termine.

La cámara vuelve a su posición al terminar el recorrido. El guardado y las órdenes del protagonista se suspenden durante la prueba. **F9** recupera tu partida. La [investigación de la sala 33](../research/muelle.md) explica por qué el recorrido se inicia solo en depuración.

## Variables de la partida

Abre **F8** y pulsa **V** o toca **Variables**. El inspector muestra una copia de los valores al abrirlo, con la partida en pausa. Usa las flechas o los botones laterales para cambiar de página. **V** o **Esc** vuelve al menú. **F8** cierra el menú. Si saltaste a una escena de prueba, **F9** recupera tu partida original.

La primera página indica la sesión, la posición, la cámara, la iluminación y el verbo seleccionado. El número de sala corresponde a la ubicación interna del motor y puede distinguir variantes de un mismo fondo. Las siguientes páginas muestran el barco, las pruebas de Mêlée, la isla y el desenlace. Para comprobar un cambio, cierra el menú, realiza la acción y vuelve a abrir **F8 → V**.

La selección de campos se define en `game/debug_inspector.hpp`, `game/debug_melee.hpp` y `game/debug_isla.hpp`. Consultar estos valores no modifica las variables ni escribe una partida.

## Colores de los personajes

### Salida EGA

**F10** alterna VGA y EGA. En la web también se puede pulsar **EGA** debajo del lienzo. La selección de vídeo dura la sesión. Al activar la prueba global del modo 4 se abandona EGA. Al pulsar F10 se desactiva la prueba global.

El motor conserva los índices de los fondos hasta consultar los pares editables de `assets/ega.json`. El generador comprime las tablas junto con los mapas de píxeles. Duplicar una sala permite reutilizar la tabla de su fondo. Cada par viaja en el píxel de trabajo con una marca distinta de los colores ARGB opacos. El motor resuelve primero la profundidad, las transparencias y las paletas locales de cada traje. Al presentar el cuadro, `Screen::expandEga` coloca el primer color a la izquierda en las filas pares y a la derecha en las impares, según el [ensayo de las franjas](../research/ega.md). La textura mide 640 × 200. Las coordenadas de la cámara, la interfaz y el ratón siguen en 320 × 200.

Los fondos personalizados RGB y las zonas pintadas directamente en ARGB conservan el color de ambos puntos. Las 16 tintas son aproximaciones modernas. El [cambio de registros](../research/ega.md#registros-de-la-costa-y-del-claro) actúa sobre ambos puntos de cada índice. En el claro 215 las flores usan las tintas 14 y 6. En las otras tres salas que reutilizan la capa 659 se conservan las tintas de la tabla SP.

La prueba `ega` de CTest recorre el mirador y compara el tramado con una segunda composición de índices. `recorrido_ega` comprueba ambas partidas. Para contrastar la traza de Windows con WebAssembly, añade `--ega` al comando de `tests/cobertura_recorrido.py`. Con la versión web servida en el puerto 8138, `python tests/ega.py` prueba la textura de SDL, los controles y el guardado en Chromium.

### Sustituciones del modo 4

Pulsa **F8 → C → F8** para alternar el modo 4. En la terraza, el índice 6 de la escultura pasa a la tinta 12 y el mismo índice del fondo pasa a la 14. Los cambios de traje se expresan al dibujar el actor con `renderMode4`, mediante pares de índice local y tinta de sala. El motor conserva las dieciséis entradas originales del atlas compartido y usa una copia local para cada dibujo. El índice de píxel 0 sigue siendo transparente.

## Iluminación y variantes de vídeo

Para probar la oscuridad, pulsa **F8 → 2** para ir al muelle. Pulsa **F8 → L → F8** o toca el botón de luz en la esquina inferior izquierda del menú. Elige Mirar y pulsa el cartel electoral. El fondo queda negro y Guybrush conserva sus colores. Responde «Está demasiado oscuro». Repite el atajo para encender la luz. La siguiente sala vuelve a la iluminación normal. Este ajuste de depuración no se guarda.

Con **F8 → C → F8**, el inicio histórico de F3 usa la tinta 5 y el prólogo de F6 omite las nubes. Al entrar andando en la grieta se activa su frase de primera visita si todavía está pendiente. La opción local de la grieta sigue disponible independientemente.

## Versión de referencia

Durante la partida, pulsa **Ctrl+V** para mostrar durante 2,4 segundos la versión de la edición VGA española que sirvió de referencia. El número de compilación de Isla figura en el nombre del paquete. El atajo no lee el portapapeles.

## Colores del fondo

[El editor](../editor/README.md#colores-de-sala) guarda pares `[color, índice del fondo]`. Cada píxel se resuelve una vez contra la paleta original. Para 0215 se aplican primero los pares de 0058 y se sobrescriben los índices que tienen una regla local. El editor cuenta píxeles del fondo fijo, por lo que un índice con cero píxeles aún puede afectar a objetos.

## Inventario en Mêlée

En las escenas de exploración, pulsa **Lista** a la derecha de **Objetos >** o usa **Q** y **A**. Aparecen hasta seis filas. Elige un verbo antes de pulsar **1 a 6** o haz clic derecho para examinar. Puedes desplazarte una fila con Q y A o con las flechas de la pantalla. Para sazonar la carne, pulsa **Usar**, elige el pétalo, desplázate hasta la carne y selecciónala. También funciona en el orden inverso.

Cuando recoges un objeto, la lista se desplaza para mostrarlo al final. Si dejas la carne en la olla y recoges el pescado, al sacar la carne vuelve a aparecer antes del pescado.

Pulsa **Páginas** para volver al inventario agrupado. El guardado recuerda la posición de la lista. Si embarcas en esa vista, el barco también se abre en modo lista. Los diálogos, el circo, el mapa y la prueba del loro mantienen sus controles propios.

### Paleta del cruce del cable

En la costa de los dos postes, **F10** activa el ciclo de la paleta EGA junto con el tramado. Para probar la paleta por separado en VGA, abre **F8**, pulsa **I** y después **7**. Cierra el menú y pulsa **Q**. Al pasar el ratón por una fila de inventario, el nombre se resalta en rojo claro. El fondo VGA no usa los dos índices que alternan. La opción se desactiva al salir de la sala y no se guarda.

En la costa, la [subida al poste](../research/postes.md#reloj-de-la-sala-48) dura 78 pasos y la bajada 75. El enganche de la polea ocupa 33 pasos. El [trayecto por el cable](../research/postes.md#movimiento-del-traje-36) ocupa 105 pasos de ida y 120 de vuelta. La velocidad depende del tamaño del personaje y de la inclinación de cada tramo. La secuencia de los trajes 35 y 36 avanza cada tres pasos. La [pose de reposo](../research/postes.md#animación-y-sonidos) empieza al llegar. Tres pasos después se detiene el efecto 10 y en la ida se inicia el 12. Guybrush permanece en el extremo otros 15 pasos antes de recuperar el traje habitual. El juego admite guardar cuando vuelve a estar quieto.

## Inventario en la isla

Pulsa **Lista** en la esquina inferior izquierda o usa **Q** y **A**. Elige un verbo y pulsa **1 a 6** o haz clic en un objeto. Cada plátano ocupa una fila. Los de la playa y los de la aldea tienen etiquetas distintas. Las dos cuerdas se pueden seleccionar por separado. Desplazar la lista permite buscar un segundo objeto sin perder el primero.

Si llegas en modo lista desde el barco, los objetos que conservas mantienen su orden. En la última página encontrarás la tinta, las mentas y la camiseta del tesoro si todavía la tienes. En la aldea puedes **Dar** las mentas a Herman y después entregarle el recogeplátanos.

Las recogidas nuevas aparecen al final de la lista. Si la tienes abierta, se desplaza para mostrar el objeto nuevo. Gastar la pólvora o entregar un plátano retira solo ese objeto. La llave de la Cabeza de Mono y los memos tienen posiciones reservadas.

**Páginas** vuelve a la vista agrupada. Al guardar la partida en la isla, el juego conserva la vista y la posición de la lista. En el mapa no se muestra el inventario. La secuencia de la boda conserva sus controles propios.

## Lectura del mapa y de la receta

Elige **Mirar** y pulsa sobre el mapa o el trozo de papel. Mientras lees, **Q** y las teclas de las filas no cambian el inventario. Pulsa **Escape** o haz clic para volver. El clic se consume al cerrar el documento, incluso si cae sobre una fila de la lista.

## Inventario del barco

A bordo, pulsa **Lista** para ver seis objetos a la vez. Usa **Q** para subir una fila y **A** para bajar, o pulsa las flechas junto a los nombres. También puedes pulsar Q o A desde las páginas para abrir la lista. Elige un verbo y pulsa **1 a 6** o haz clic en la fila correspondiente. Para probarlo en la cocina, elige **Usar**, selecciona el cereal, desplázate hasta que ya no se vea y pulsa el caldero. La orden conserva el ingrediente.

**Páginas** vuelve a la página del último objeto elegido. Al recoger algo en el barco, la lista avanza hasta el final. Desde 0.62.56, la lista conserva el orden de recogida de Mêlée al embarcar y al llegar a la isla. Si cargas una partida antigua, los objetos sin historial mantienen el orden de las páginas. Las nuevas recogidas se ordenan cronológicamente. Las partidas guardadas en el barco conservan el orden y, si usas la lista, la fila desde la que estabas mirando.

Abre **F8 → Viaje → Bodega** y pulsa **Objetos >** para pasar de página. Selecciona **Usar** y pulsa un objeto. En la cocina, los mismos cuatro objetos esperan que elijas un destino. Para comparar las respuestas sin alterar tu partida, salta a **F8 → Viaje → Cocina** y vuelve con **F9**.

| Objeto | Página y fila | Fuera de la cocina |
| --- | --- | --- |
| Mapa | 2, 5 | Abre el mapa. Un clic vuelve a la sala. |
| Camiseta de Carla | 3, 2 | Guybrush explica cómo piensa cuidarla. |
| Pastillas de menta | 4, 5 | Guybrush prueba una pastilla. |
| Camiseta del tesoro | 6, 3 | Guybrush comenta que no le cabe. |

Para comprobar las consecuencias de descartar objetos, usa **F8 → Viaje → Receta con ingredientes**. Echa una camiseta al caldero y guarda con **F2**. Al cargar con **F4**, la otra camiseta sigue a bordo y no se ha completado ningún ingrediente. Si pruebas primero el mapa en el caldero, Guybrush lo conserva y recuerda el intento cuando lo quemas.

Los textos se editan en `game/dialogues/carla.json`, `tesoro.json`, `tienda.json`, `vendedor.json`, `sopa.json` y `camarote.json`. La selección de objetos está en `game/rooms/costa.hpp`. El estado del guiso se guarda en `game/puzzles/sopa.hpp`.

## Interacciones a distancia (0.61.4)

En el selector de depuración, elige **Rutas → 2** y usa Mirar sobre el sol del río. El personaje permanece en su sitio. La siguiente entrada normal en el cauce omite el comentario sobre el calor. Las partidas anteriores conservan el comportamiento inicial. El guardado añade la marca opcional `SUN` antes de `PEAK` después de interactuar con el sol.

En **Brújula y llave**, examina el cuadro situado a la izquierda de la llave. La inspección y las demás respuestas del cuadro se ejecutan sin acercarse al capitán. Cruzar la línea de alarma al intentar llegar a la llave sigue activando la búsqueda.

En el [editor de salas](../editor/README.md) puedes cambiar la propiedad `interactAtDistance` del cuadro y el sol. El editor conserva las coordenadas del punto de llegada al activar la opción. La prueba nativa contrasta las frases, la posición, la alarma y el guardado. `python tests/distancia.py` comprueba la aparición y retirada del texto en la web.

## Bodega del barco (0.61.3)

En **F8 → Viaje → 3** puedes abrir y examinar los barriles del extremo derecho y el grupo de baúles delante de la escalera. Para probar el vino, abre y mira dentro del baúl de la esquina inferior derecha. Selecciona Abrir, Cerrar o Mirar sobre el vino del inventario. Mirar tiene dos páginas. Los textos se editan en `game/dialogues/camarote.json`.

`python tests/bodega.py` compara las dos zonas animadas con los seis PNG de la sala 8 en Chromium. Requiere el servidor web local y Playwright. La prueba nativa de depuración verifica las respuestas de los dos objetos, la inspección y conservación del vino y la selección de efectos.

## Máscaras de objeto (0.61.2)

Para cambiar la silueta de un objeto, edita `assets/object-masks/SSSS-OOOO-P.png`. Usa el número de sala, el de objeto y el plano, empezando en 1. Conserva el modo de un bit y el tamaño de la imagen de color. Por ejemplo, el baúl abierto del camarote usa `0007-0084-1.png` y `0007-0084-2.png`. Una zona negra elimina la oclusión anterior de ese plano. Una zona blanca oculta el personaje. Si dos imágenes se solapan, prevalece la última dibujada.

El compilador exige tantos planos por imagen como máscaras declara la sala. El motor solo lee los PNG compilados. Los cinco JSON parciales conservan la evidencia de los datos que faltan en los bloques originales. Sus PNG usan la [hipótesis de continuidad en disco](../research/planos-vga.md). En el baúl se ha retirado la comparación de colores con el fondo. La visibilidad depende de la profundidad del área del personaje.

Ejecuta `python tests/mascaras_objetos.py` para comprobar los enlaces y dimensiones. La prueba nativa de depuración contrasta los dos estados del baúl, el armario de la bodega y la imagen del fuerte. Las huellas de referencia se deben revisar al cambiar esos recursos intencionadamente.

## Composición del laberinto (0.61.1)

Cada capa de `game/rooms/laberinto.json` contiene un identificador de imagen y su posición en la sala. El compilador asocia a cada PNG de la sala 39 una máscara de un bit del mismo tamaño en `assets/object-masks/0039-NNNN-1.png`. Al mover una capa en el editor, la imagen y la máscara se desplazan juntas.

Al dibujar el fondo, `Screen` descarta los planos compuestos del fotograma anterior. La primera pieza copia la máscara base en un búfer de trabajo. Cada pieza reemplaza su rectángulo en coordenadas de sala y se recorta contra los bordes. La cámara se aplica al consultar ese plano durante el dibujo del personaje. Así, una pieza que quede fuera de la vista también conserva su posición durante el desplazamiento.

`tests/debug.cpp` compara la visibilidad de un dibujo opaco en las 30 parejas, con la cámara en 0, 160 y 320. Las huellas corresponden a las posiciones de referencia de [la investigación](../research/planos-vga.md). En estas parejas el reemplazo y la unión de bits coinciden. La versión 0.61.2 extiende el reemplazo al resto de imágenes de objeto tras localizar la rutina de escritura.

## Profundidad y máscaras (0.61.0)

`game/rooms/NNNN.json` enumera las máscaras de la sala en `masks`. Cada archivo de `assets/masks` es un PNG de un bit del mismo tamaño que el fondo. El compilador incorpora los planos en ese orden. En `areas`, `depth` cero dibuja al personaje delante. Los valores 1 y 2 seleccionan respectivamente el primer y el segundo plano. Los bits blancos ocultan al actor. Las coordenadas de la máscara incluyen el desplazamiento de la cámara. Si se solicita un plano superior al último disponible, el motor usa el último. Sin máscara, se dibuja todo el actor.

El camarote (7), la bodega (8), la tienda (30), el astillero (59), el santuario (69) y el acantilado (70) tienen dos planos. El segundo del camarote está vacío en los datos originales. Se conserva para que un actor en profundidad 2 pueda pasar delante de lo que oculta el plano 1. La prueba `tests/debug.cpp` compara las huellas de los planos originales. Si cambias esas imágenes de forma intencionada, revisa las huellas de referencia de la prueba.

Las máscaras locales de objetos se conservan aparte en `assets/object-masks`. Los nombres indican sala, objeto y número de plano. Hay 593 PNG con todos los bits en el bloque y cinco PNG con dos bytes inferidos por imagen. Cada signo de interrogación en los JSON parciales representa un píxel sin información en el bloque.

## Música en la web

En la versión 0.31.0 el indicador junto al botón de música distingue reproducción, pausa, silencio, falta de dispositivo y escenas sin tema activo. Si el navegador bloquea el audio, pulsa **Activar audio** o toca el lienzo. Para comprobar la salida abre **Debug → Mêlée → Bar SCUMM**. Vuelve con F9. El menú y la pausa detienen la reproducción. El indicador refleja el sintetizador y el contexto web, no el volumen del sistema ni de la pestaña.

La apertura suena hasta que se salta o termina. El mapa y el bosque tienen piezas distintas. La tienda de vudú espera a que el personaje entre. La segunda parte tiene su propia cabecera y el debate de la tripulación inicia una pieza que puede continuar en el camarote. Entrar al camarote desde debug no inicia el debate. La secuencia de la olla usa el tema de misterio y lo detiene al salir de la cocina. Las partidas no almacenan la posición de reproducción de las notas.

Las partituras de **assets/music** alimentan el sintetizador. Los 70 archivos de **assets/sounds** contienen efectos AD editables. El sintetizador acepta los 70. Las cabeceras de juego hacen referencia a 62 efectos distintos. El motor calcula la modulación en pasos enteros al ritmo del controlador AdLib y sintetiza el sonido a 44.100 Hz. La forma de onda y la envolvente de los operadores son aproximaciones.

En la configuración AdLib, los efectos de grupos distintos pueden sonar a la vez. Dentro de un grupo, un efecto nuevo sustituye al anterior si su prioridad es igual o superior. La música ocupa el controlador mientras se reproduce. Los efectos solicitados durante la música se descartan al generar el audio. Para escuchar uno, abre **Debug → Viaje → Receta con ingredientes**, pulsa **Objetos >** una vez y usa la tinta con la olla. No hay música de fondo en ese momento. El indicador se refiere a la música. **Silenciar audio** y la tecla M en escritorio silencian también los efectos.

La subcarpeta **assets/music/roland** contiene las 19 versiones alternativas RO en MIDI y JSON. El juego usa las partituras AD. El archivo MIDI representa una pasada y conserva los marcadores de sincronización. La repetición está indicada en el JSON. Comprueba los eventos con `python tests/roland.py` y las partituras AD con `python tests/partituras.py`.

Cada archivo de efecto define la prioridad, el grupo, las voces, los instrumentos y sus cambios. Por ejemplo, **0021.json** corresponde a la campanilla de la tienda. Tras modificarlo recompila el juego. La síntesis es aproximada y el avance actual de las modulaciones usa el reloj nominal del controlador. Las herramientas de investigación y comparación con el original se mantienen fuera del paquete jugable.

## Modo debug

Abre el selector con **F8** o **Debug** en la web. El juego se detiene mientras el menú muestra la sala y las coordenadas del personaje. Haz clic o toca una pestaña y una fila. Con teclado cambia de grupo con izquierda y derecha y pulsa **1–6**. También puedes elegir con arriba y abajo y confirmar con Intro.

| Tecla | Mêlée | Equipo | Viaje | Isla | Rutas | Aldea | Ídolo | Llave | Lava | Fantasmas | Capitán | Raíz | Boda | Final |
|---|---|---|---| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Mirador | Otis en la cárcel | Camarote | Parte III | El fuerte | Mapa norte | Mapa este | Choza abierta | El segundo folleto | Cubierta con collar | Puerta izquierda | Raíz en la bodega | El muelle de Mêlée | LeChuck en el altar |
| 2 | Muelle | Reclutar a Carla | Cocina | Llegada a la playa | Cauce del río | Entrada al poblado | La nariz sin el mono | Devolver el recoge-plátanos | Entrada sin guía | Tripulación dormida | Brújula y llave | Salida con la raíz | El muelle despejado | Las seis réplicas |
| 3 | Bar SCUMM | Tienda de vudú | Bodega | Explorar la playa | Terraza | Cuenco de fruta | Imitación del mono | La llave y la barca | Entrada con guía | Pollos fantasma | Llave recogida | Regreso al poblado | Camino de la iglesia | Vuelo sobre Mêlée |
| 4 | Calles del pueblo | Pedir crédito | Camarote con llave | Mapa de la jungla | Cima | Encuentro al salir | Paso abierto | Oreja gigante | Cruce de las cuevas | Con la pluma | Escotilla cerrada | Charla con el mono | El arco de la calle | La máquina de grog |
| 5 | Mapa | Negociar con Stan | Receta con ingredientes | El mono y los plátanos | Charca con agua | Choza de invitados | Los ídolos | Boca abierta | Sexta cueva | Segundas cosquillas | Plato de las ratas | Botella de seltz | Puerta de la iglesia | Cerveza en el suelo |
| 6 | Mansión | Embarque | Isla a la vista | La grieta y los remos | Remar desde el sur | Agujero en el suelo | Regreso con el mini-ídolo | Pasillo de las setas | El acantilado | Con la jarra | Tinaja de manteca | El barco ha partido | Interrumpir la boda | Cerveza en la mano |

### Objetos de prueba

Salta primero a un destino. Pulsa **I** o abre **F8 → Objetos**. Elige un número o toca una fila. Puedes añadir varios objetos seguidos. Cierra con **F8** para probarlos. La fila 1 añade 100 doblones cada vez, hasta el límite del guardado. Las demás opciones dependen de la etapa.

- En Mêlée puedes añadir el mapa, el pollo de goma, el pétalo, las pastillas de menta o la pala pagada.
- A bordo puedes conseguir el diario con su marcapágina, la pluma y la tinta, el cereal con la llave, la receta con canela o el lote de cacerola, bandera y vino. La receta también prepara el cereal, la llave y el baúl abierto.
- En la isla puedes añadir el plátano de la playa, los otros cuatro plátanos o las dos cuerdas. En la playa pulsa **Objetos >** para pasar de una página del inventario a otra. El mapa de la jungla se muestra a pantalla completa.

Los saltos usan una ruta preparada. Un salto nuevo o **R** vuelve al inventario inicial de ese destino. **F2** y **F4** guardan y recuperan una copia temporal mientras sigues en depuración. **F9** descarta la prueba y recupera la partida normal.

**Isla** permite probar la parte III independientemente del viaje. Elige **1** para ver el vuelo sobre el mar y a continuación el título con la pista 106. Esc durante el vuelo pasa al título. Desde allí Esc avanza a la playa y luego permite saltar por separado al mono y a Herman. Cuando estés solo, haz clic para levantarte. Con **3** puedes empezar a explorar directamente. Prueba a coger el plátano del suelo, mirar el papel del árbol, usar la barca o caminar hacia la jungla. La pista 116 suena en el mapa. Pulsa en la playa del sur para regresar.

### Los cinco mapas y el fuerte

En **F8 → Isla → 4** empiezas en el mapa sur. Pulsa en la esquina superior izquierda para ir al oeste. Espera a que termine el trayecto y pulsa el fuerte, al final del camino de la montaña. Elige **Coger** y pulsa la cuerda entre las piedras, abajo en el centro. Sal por el camino de la derecha y pulsa la esquina inferior derecha del mapa oeste para volver al sur. La cuerda permanece en el inventario hasta que la ates.

Al entrar en el mapa de Isla Mono, deja el cursor en terreno libre para ver el nombre de Guybrush y, si está presente, el del mono. El motor espera dos pasos y muestra cada nombre durante 60 pasos. Apunta a una playa o a la grieta para ver su nombre junto al cursor. El cauce seco del centro y del este pasa a llamarse «río» cuando vuelve el agua.

En Mêlée, las luces del mapa identifican el astillero una vez visitado. La marca opcional `YARD` conserva la visita si Guybrush aún no ha hablado con Stan. En una partida antigua se reconoce el lugar si la partida se guardó allí o ya se conocía a Stan.

Para comprobar la estela, selecciona **F8 → Rutas → 6** y pulsa en el mar a la derecha de la barca. Cada marca queda donde se produjo la remada y se desvanece en ocho pasos. Al salir del sector se retiran todas. La estela es transitoria y se reinicia al cargar. Al elegir un destino del mapa, el protagonista y el mono que lo sigue avanzan hasta cuatro píxeles por paso. Al pulsar terreno libre vuelven a uno.

El borde superior del mapa sur da acceso al centro. La charca está al sureste. La cuerda que cuelga en la charca seca está fuera de alcance. Con agua puedes recogerla en el suelo. Desde el centro puedes continuar a pie hacia el este. La costa norte se puede alcanzar en barca desde el este o el oeste.

Al desembarcar puedes leer las notas de las playas oeste y norte, mirar la botella de la playa este y volver a leer los memos en la tercera página del inventario. Hay otra nota en la charca. El guardado ATLAS conserva el sector, el último embarcadero, la región del mono y las notas. El pueblo y la explanada siguen pendientes. El seguimiento del mono al cambiar de mapa es aproximado.

### El cauce y la charca

Desde **F8 → Isla → 4**, pulsa arriba en el mapa sur para ir al centro. En la mitad izquierda, pulsa el cauce del río. Puedes examinar la roca y leer la nota que hay debajo. Ambos objetos se guardan en la tercera página del inventario. Vuelve al mapa por el camino inferior, junto a los pies de Guybrush.

Pulsa la charca en el sureste del mapa central. Con la charca seca prueba a coger la cuerda colgada. Puedes usar **Mirar** y **Hablar a** con el personaje de la charca.

En la sesión de depuración, **I → 5 → F8** activa el estado con agua. Cambian el cauce, dos mapas, la charca, las animaciones y los caminos transitables. La opción deja la cuerda en el suelo. Elige **Coger** y pulsa sobre la cuerda junto al cuerpo. Se puede guardar con F2 y cargar con F4 en ambos estados. La secuencia original que inicia la restitución del agua está pendiente. Para volver a la charca seca reinicia el destino de depuración.

### La terraza y la cima

En el cauce, pulsa los peldaños de la izquierda o elige **Usar** y pulsa sobre ellos. En la terraza puedes examinar el arte primitivo y leer la nota del suelo. Los peldaños de la derecha llevan a la cima. Para volver, pulsa el camino inferior de la izquierda en la cima y después la salida inferior de la terraza.

Avanza hacia la derecha de la cima hasta que la cámara se desplace. Camina hasta el extremo del saliente. La ventana que aparece forma parte de la escena. Espera al rebote y a la frase de Guybrush. Después se puede guardar. El estado PEAK mantiene cerrado el borde roto al volver y al cargar.

**F8 → Rutas** permite probar las zonas nuevas por separado. Los destinos 2 a 5 incluyen la cuerda del fuerte. El destino 5 activa el agua y deja la otra cuerda en el suelo. El 6 prepara las dos cuerdas atadas, los remos instalados y la barca en el sur. La nota inicial de la terraza funciona. Quedan pendientes sus cambios posteriores, las acciones sobre la escultura y los encuentros de la cima.

### La grieta y los remos

Para probar la frase de la primera visita, elige **F8 → Isla → 4**. Desde la jungla pulsa **F8 → I → 7 → F8** y entra en la grieta caminando. La opción «Grieta (modo 4)» activa la variante local del guion. El salto directo a la sala omite la entrada. La partida conserva tanto la opción como la marca de diálogo. Las partidas anteriores empiezan con las dos desactivadas. El fondo sigue siendo el recurso VGA, sin emulación de la tarjeta de vídeo.

Pulsa la grieta en el centro del mapa sur para llegar hasta el borde. La cuerda del fuerte ya se recoge jugando. La segunda se recoge en la charca tras activar el agua desde depuración. En una sesión de prueba pulsa **I → 4 → F8** para obtenerlas o ve directamente a **F8 → Isla → 6**. Las cuerdas y los remos tienen una página propia de inventario. Usa **Objetos >** para pasar de página.

1. Elige **Usar**, pulsa una cuerda y después la rama gruesa del borde izquierdo de la grieta.
2. Elige **Usar** otra vez, pulsa la otra cuerda y después la raíz robusta del nivel intermedio. El personaje bajará por la primera cuerda.
3. Pulsa **Coger** y elige los remos del fondo. Para subir pulsa la salida **jungla** de la esquina inferior izquierda.
4. Camina hasta la playa del sur del mapa y usa la barca. Los remos quedan en ella. Para ir al oeste pulsa el borde izquierdo a media altura. Para ir al este pulsa la esquina superior derecha. Pulsa una playa para desembarcar. Si vuelves andando, la barca se queda en la última playa donde atracaste.

Puedes guardar en cada nivel al terminar el movimiento. La extensión GAP conserva las dos cuerdas, los remos, la navegación y el punto de regreso. Al cargar, el nivel se deduce de la posición. Se admiten las partidas anteriores sin esa extensión.

### El poblado y la choza

Desde **F8 → Aldea → 2**, pulsa con el botón derecho sobre las chozas del fondo o usa **Mirar**. Prueba la choza elevada antes y después de visitar una de las cinco bajas. Para las que ya conoces, **Ir a** produce una respuesta distinta de **Mirar**. La memoria se conserva al guardar. Puedes cambiar las zonas en [Salas](http://127.0.0.1:8139/salas) y los textos en el guion de la isla, buscando `hutEmpty`, `hutAgain`, `hutKnown`, `hutDistant` y `hutProbably`.

Pulsa **F8 → Aldea → 3** para empezar junto al cuenco. El salto prepara la barca con remos en la playa norte y el plátano de la playa en el inventario.

1. Elige **Coger** y pulsa sobre los dos plátanos. Camina hacia la derecha.
2. Espera al final de la presentación o pulsa **Esc**. Elige la tercera respuesta para ir directamente a la choza. Las otras opciones permiten ofrecer un objeto o esperar a la captura.
3. En la choza, coge la calavera del suelo. Elige **Abrir** y pulsa en la tabla que queda a la vista. Puedes guardar aquí y cargar para comprobar que sigue abierta.
4. Pulsa en el agujero y espera a que termine la fuga. Si llevas el recoge-plátanos, Guybrush lo devolverá al soporte y volverá al agujero. **Esc** permite saltar la ida al soporte. Después de entregar el mini-ídolo, usa la puerta para conservar el recoge-plátanos. Si está cerrada, ábrela primero. Al volver al mapa norte conservas los plátanos.

Usa el destino 4 para repetir el encuentro, el 5 para explorar la choza y el 6 para probar la salida. **F9** vuelve a la partida anterior al salto.

### La explanada

Guybrush entra desde el este por el objeto 139 y camina de (167,126) a (224,136) en siete ciclos. Si lo sigue el mono, SC 43 espera ocho ciclos para situarlo en esa entrada. Al acabar la marcha de Guybrush aún faltan tres pasos del motor para que aparezca. El campo `COMPANION` conserva la espera restante al guardar. Al volver del santuario, el objeto 160 está en (813,84). La proyección al suelo lo coloca en (813,85) y tarda dieciséis ciclos en alcanzar (790,104). Una nueva orden interrumpe el recorrido. Los puntos de entrada del río y la charca también proceden de los objetos de sus salas.

[viajes.py](../research/viajes.py) contrasta las dos entradas y cada ciclo de marcha con las rutinas originales. Ejecutar `python research/viajes.py build/isla-windows-x64/Release/prueba_isla.exe` después de compilar las pruebas. Se usa una explanada sin visita de Herman para aislar la marcha.

Con **F8 → Ídolo → 1** empiezas en el mapa este. El mono ya ha comido cinco plátanos, la barca espera en la playa este y la fruta del poblado ya está recogida. Todavía faltan las dos últimas piezas de fruta en la ruta normal.

1. Pulsa en la explanada, en la parte derecha del mapa. Avanza hacia la derecha hasta los tótems. El destino 3 te deja directamente junto a ellos.
2. Elige **Tirar** y pulsa la nariz que sobresale del tótem izquierdo. Cuando se abra el paso, camina unos pasos a la derecha. Si vienes con el mono, espera a que imite la maniobra. Con el destino 2 puedes comprobar qué ocurre sin él.
3. Pulsa en la cabeza gigante. Entre los ídolos, busca el pequeño justo a la derecha del protagonista. Usa **Coger**. El mini-ídolo aparece en la misma página de inventario que la calavera.
4. Camina hacia la izquierda hasta el borde y sal. Sigue hacia la izquierda por la explanada hasta la jungla. En la playa este usa la barca y rema hacia el norte. Desembarca en la playa norte y ve al poblado.
5. Camina hacia el cuenco y vuelve hacia la salida. Elige la primera respuesta. Cuando te pidan una ofrenda, pulsa el mini-ídolo. Si has cambiado de página, búscalo con **Objetos >**. El destino 6 prepara este último encuentro directamente.

### La ofrenda

Desde **F8 → Aldea → 4**, pulsa **I → 6 → F8** para añadir el mini-ídolo. Para recogerlo jugando, sigue la ruta de [la explanada](#la-explanada). Espera al encuentro o pulsa Esc una vez cuando hablen. Elige la primera respuesta. Tras escuchar la petición, pulsa **mini-ídolo** en el inventario. Si tienes otra página abierta, usa **Objetos >** hasta verlo. También puedes probar otros objetos. Si los rechazan, los conservas. Tendrás unos veinte segundos desde la petición antes de que te lleven a la choza.

Tras el agradecimiento, camina hacia la izquierda y entra por la puerta abierta. Usa **Coger** con el recogeplátanos y sal por esa misma puerta. El utensilio cabe por la puerta, pero no por el agujero. Al volver al poblado, la ofrenda sigue entregada.

### Encuentros con Herman

En **F8 → Rutas → 4** camina hacia el centro de la cima y espera. Herman entra desde abajo. La tecla **5** en la pestaña Rutas lleva a la charca. Para probar cómo cambia su presentación visita ambos lugares en la misma partida sin volver a elegir un destino de depuración.

Los saludos, respuestas y preguntas se editan en `game/dialogues/herman.json`. Las claves conservan el desplazamiento del texto para cotejarlo con SC 92. Las ramas se encuentran en `game/cinematics/charla_herman.hpp` y los recorridos en `game/cinematics/visita_herman.hpp`. El campo opcional `VISITOR` conserva las visitas a los dos lugares y el progreso de la charla. Las partidas antiguas parten sin esas marcas. El guardado durante la conversación queda deshabilitado hasta recuperar el control.

Ejecuta `python research/herman.py` para contrastar los textos y los recorridos con los originales. Con el servidor web en el puerto 8138, `python tests/herman.py` comprueba la primera visita a la cima y `python tests/cumbre.py` continúa hasta el saliente.

Las tres playas comparten una visita de Herman. Tras caminar, espera a que se acerque. La partida conserva la visita en el campo opcional `SHOREVISIT`. La prueba `python tests/herman_playa.py` comprueba la llegada, las respuestas, la salida y la recarga desde la ranura temporal de F8.

En la explanada, elige **La nariz sin el mono** en F8 y camina hacia la derecha. Si te acompaña el mono, la visita de Herman queda descartada. El campo opcional `PLAZAGUEST` conserva la marca de visita y la espera del movimiento de cámara tras acercarte al objeto 140. La prueba `python tests/herman_plaza.py` compara las dos situaciones.

### La llave de Herman

**F8 → Llave → 1** empieza en la choza después de la ofrenda. Coge el recogeplátanos de la pared. Sal por la puerta, camina hacia la derecha y habla con Herman. Elige «Tengo tu recoge-plátanos». También puedes elegir **Dar**, pulsar el recogeplátanos del inventario y después a Herman. A cambio recibes la llave de la Cabeza de Mono.

Desde el poblado, ve a la playa norte. Usa la barca y rema hacia el sureste hasta el mapa este. Desembarca y ve a la explanada. Si el mono ya sujeta la nariz, pulsa en la cabeza gigante para acercarte. Si la puerta está cerrada, primero resuelve [el puzle del tótem](#la-explanada).

Para comprobar el cierre de la boca, elige **F8 → Llave → 5**. Ya en la explanada, pulsa **F8 → I → 7 → F8**. La boca se cierra y vuelve a abrirse en 1,2 segundos. El acceso sigue desbloqueado. Durante la animación se suspenden las órdenes y el guardado. **F9** vuelve a tu partida. Esta prueba combina dos [secuencias de la sala 12](../research/oreja.md) sin añadir una nueva condición al puzle.

**F8 → Llave → 4** empieza en la vista de los ídolos con la llave. Elige **Usar**, pulsa la llave y después la oreja gigante de la derecha. Si la llave no está a la vista, cambia de página con **Objetos >**. Tras la animación, pulsa la cabeza abierta. Guybrush baja al pasillo. Camina hacia la derecha para ver las setas. Para volver, pulsa la abertura superior de la izquierda, sobre la escalera. La cueva del extremo derecho lleva al laberinto.

### El laberinto de lava

### El favor del poblado (0.52.0)

Tras entregar el mini-ídolo, vuelve al poblado desde el mapa norte. Si te despides antes de pedir ayuda, puedes volver a entrar. Puedes preguntar por el dinero y el barco una vez. Busca a alguien y pregunta por la pócima y las cuevas, en cualquier orden. Entonces podrás ofrecerte a recuperar la raíz. El grupo te explicará para qué sirve la cabeza de navegante. Aún tienes que darles el folleto.

Para repetir la conversación desde **F8 → Lava → 1**, pulsa **I → 6 → F8**. Usa las cifras o pulsa una frase. Esc adelanta las respuestas hasta el menú siguiente. F9 restaura tu partida anterior. El salto sin repetir el favor deja el intercambio disponible directamente.

Desde 0.54.0 abre [Ramas](http://127.0.0.1:8139/ramas) para cambiar las opciones y probar los resultados antes de compilar. Elige un menú a la izquierda y edita una respuesta. En **Condiciones y memoria**, selecciona cuándo se ofrece y qué hechos se recordarán. La columna de prueba conserva su propio recorrido. **Reiniciar** borra la memoria de prueba. **Volver a hablar** conserva los temas agotados al despedirte. Cambiar **Barco perdido** reinicia la simulación.

El motor aplica las decisiones en `game/cinematics/favor.hpp`. Las ramas están en `game/dialogues/favor.json` y se validan en `tools/ramas.py` antes de generar la tabla en C++. Consulta la [guía del editor](../editor/README.md) para añadir un menú. En `game/dialogues/playa.json` puedes editar la apertura en `villageFavor`, las preguntas y respuestas en `favor…` y la entrega en `villageGuide`. Las pruebas son `tests/debug.cpp` y `tests/favor.py`.

**F8 → Lava → 1** empieza en el poblado con el folleto de Stan II a la vista. Tras conseguir la llave de Herman, pulsa **Dar**, selecciona el segundo folleto y pulsa sobre los caníbales. Esc permite saltar por separado la oferta, el primer plano y las indicaciones. Recibirás la cabeza de navegante cuando el grupo se haya retirado. Vuelve al pasillo por la boca abierta y camina hasta la cueva del extremo derecho. Usa **Objetos >** para encontrar la cabeza junto a la llave. En el pasillo, pulsa sobre ella para llevarla en la mano. Con **Usar** puedes guardarla y volver a sacarla.

Con la cabeza guardada, **Mirar** fuera del laberinto abre un primer plano. Pulsa en la imagen o usa Esc para volver a la sala. **Hablar** mantiene su propia conversación. En el poblado, **Usar** hace una búsqueda sin resultado. Las frases de la primera búsqueda se editan en `navigatorSearch` y la conclusión en `navigatorNothing` dentro de `game/dialogues/playa.json`.

**F8 → Lava → 3** empieza en el extremo del pasillo con el navegante equipado. Entra por la derecha. Sigue la dirección de la cabeza. La primera indicación aparece automáticamente una vez. Para volver a leerla pulsa en el nombre del navegante mientras lo llevas en la mano. En depuración hay una marca amarilla sobre la cueva o el paso recomendado. Pulsa cerca del borde central del laberinto, arriba o abajo según la indicación, para cruzar de una mitad a otra. El cruce de cámara tarda unos cuatro segundos. Se recompone la mitad que queda fuera de vista una vez que la cámara y Guybrush han terminado de moverse.

Cada cueva acertada suma un paso. Un fallo resta uno y volver por la entrada permite regresar al pasillo. El sexto acierto conduce al acantilado. Allí se ve el barco fantasma y puedes regresar por la cueva izquierda. Pulsa sobre el barco para embarcar.

Si miras la cabeza mientras busca la salida, Guybrush dice que está mareada y confusa. La [primera explicación automática](../research/laberinto.md#primera-explicación-y-consulta-manual) espera a que tenga una dirección. El bloque opcional `PROBE` conserva la espera de la búsqueda y la orientación del actor auxiliar. El bloque opcional `TRIALS` permite [salir antes de terminar la búsqueda](../research/laberinto.md#salir-durante-la-búsqueda) sin consumir los sorteos que aún no corresponden. El bloque opcional `RETRY` guarda cuánto falta para el siguiente intento, las máscaras de puertas y pasos ya probados y si hubo cambio de pieza. Así se puede [retomar la búsqueda](../research/laberinto.md#desviar-la-marcha-durante-la-búsqueda) desde la posición de Guybrush tras una nueva orden. El bloque `BEARING` conserva por separado los pasos pendientes del [giro del navegante](../research/laberinto.md#entrega-de-la-salida-y-giro), si aún espera leer la salida y su orientación. Las partidas sin ese bloque no tienen un giro pendiente.

Al completar las seis salidas, Guybrush espera un segundo y guarda la cabeza. Si vuelves al pasillo con ella en la mano, se guarda cuando te alejas de la cueva y terminas de caminar. El bloque opcional `NAVIGATOR` conserva la primera indicación, la espera pendiente, la vigilancia del pasillo y la primera búsqueda. Las partidas anteriores no conservan esos cuatro datos.

El destino 2 permite probar la entrada sin el navegante. El 4 empieza junto al cruce superior, el 5 tiene cinco aciertos y el 6 muestra el acantilado. Puedes guardar antes o después del desplazamiento de la cámara.

## El collar del navegante

Con **F8 → Lava → 6** empiezas en el acantilado. Pulsa **T** y selecciona la cabeza de navegante en el inventario. Elige la segunda frase para pedirle el collar. Puedes pulsar las teclas 1 a 4 o tocar cualquier punto de la fila de una respuesta. Las cuatro filas empiezan en las coordenadas verticales 161, 171, 181 y 191. Al terminar la frase de Guybrush se registra la elección y contesta el navegante. Un clic adelanta una frase y Esc abrevia el intercambio.

Para obtener permiso, completa cuatro súplicas o cuatro amenazas. Las dos series se cuentan por separado. Puedes despedirte con la cuarta respuesta, guardar y retomar el diálogo más tarde. Las partidas anteriores empiezan sin respuestas registradas.

Usa **U** sobre la cabeza para guardarla si la llevas en las manos. Pulsa **Objetos >** para pasar a la página del collar. Usa **U** sobre el collar y comprueba que cambia a «collar en Guybrush». Puedes quitártelo antes de embarcar.

## La cubierta del barco fantasma

La música 111 suena en cubierta y se corta al volver al acantilado. En el calabozo, el guardia espera a que termine la conversación para iniciar un ciclo de ronquidos. Las letras sobre su cabeza acompañan los efectos 51 y 52. En **F8 → Fantasmas → 3** las tres gallinas levantan las alas. Las dos últimas activan el efecto 58 al levantarlas.

Al usar las herramientas, las alas se pliegan y el juego alterna golpes de dos pasos con los efectos 54, 55 y 56. El cajón se abre tras la primera pausa. Después de la segunda suena la pieza 53. Se puede volver a interactuar una vez terminada. Los tiempos se calculan a partir de la partitura a 30 pasos por segundo.

Con **F8 → Fantasmas → 1** puedes comprobar el brillo del collar en cubierta. Camina hacia la escotilla y pasa a las literas. El mismo efecto aparece en la bodega, el camarote, el almacén y el calabozo. El traje 51 contiene los cuadros laterales. Elige la acción 6 si Guybrush está quieto al empezar el ciclo y la 7 si camina.

SC 73 espera 19 pasos en reposo o 6 en marcha. El motor convierte la espera aleatoria posterior de 0 a 100 unidades en 0 a 34 pasos, con el mismo criterio usado para la llegada a cubierta. Esta conversión está pendiente de medición en DOS. La fase del brillo se reinicia al cambiar de sala o cargar una partida. La posesión y el uso del collar se conservan.

Para probar la llegada sin collar pulsa **F8 → Lava → 6** y haz clic en el barco. Guybrush se acerca a los fantasmas. Escoge una de las cuatro excusas con el ratón, el dedo o el teclado. Todas conducen de vuelta al acantilado. En la siguiente visita sin collar la huida es automática.

Si llevas puesto el collar, Guybrush se vuelve invisible en cubierta. Puedes caminar, mirar al perro y al fantasma borracho, abrir y cerrar la puerta izquierda, guardar y cargar. Para volver pulsa en la cueva sobre la barandilla central. La música se interrumpe cuando te descubre la tripulación.

La animación de la llegada, la mirada de los personajes y los tiempos son aproximados.

## La pluma y la jarra

En **F8** pulsa **Fantasmas** abajo a la derecha. También puedes pasar de Lava a Fantasmas con la flecha derecha. El destino 1 empieza en cubierta con el collar puesto. Pulsa en la escotilla del suelo a la derecha de la tripulación y cruza el pasadizo de la derecha para llegar a la bodega.

En el destino 3 puedes **Coger** un pollo o recoger directamente la pluma. Vuelve por la puerta izquierda. Pulsa **Usar**, selecciona la pluma junto al collar y haz clic en los pies del fantasma, justo a la derecha del poste de su litera. Repite la acción. El destino 5 empieza después de las primeras cosquillas. Usa **Coger** en la jarra que cae al suelo. La escalera izquierda regresa a cubierta.

Se puede guardar y cargar entre las dos cosquillas. 

## La botella de seltz

1. Abre **F8 → Raíz → 2**. Guybrush ya tiene la raíz. Haz clic en la cueva del extremo izquierdo del acantilado. El rótulo da paso al poblado.
2. Espera a que aparezca el mono y elige una de las cuatro frases. Los habitantes regresan con la botella. **Esc** permite saltar el rótulo y, por separado, la entrega. La botella ocupa el lugar de la raíz en la última página del inventario y se conserva al guardar.
3. En el poblado, pulsa en el camino bajo el arco, a la derecha de Guybrush. La salida se llama «jungla». El barco ya se ha marchado.
4. En la primera conversación, elige **3 → 1 → 1 → 1** para preguntar por el barco, averiguar dónde se celebra la boda y despedirte. Puedes repetir el diálogo desde **F8 → Raíz → 6**. La tripulación llega al acantilado.

## El desenlace

1. **F8 → Final → 1** reanuda la conversación después de la marcha de Elaine. La primera respuesta abre seis réplicas que desaparecen a medida que se eligen. Se pueden usar las teclas **1** a **6** o tocar una frase. La cuarta respuesta del menú inicial permite ver la escena de la botella atascada.
2. Espera al vuelo sobre Mêlée y a la llegada de Stan al astillero. Puedes saltar tramos de estas escenas con **Esc**. La botella de seltz ya no está en el inventario.
3. Cuando Guybrush se quede atrapado en la máquina, pulsa sobre la escena para levantarte. Tienes unos nueve segundos. Elige **Coger** y pulsa sobre la botella del suelo, delante de la máquina roja. Elige **Usar**, pulsa sobre la cerveza en el inventario y luego sobre LeChuck. Si se agota el tiempo o intentas caminar, Guybrush puede caer en el astillero, el gimnasio, el callejón o el muelle. Si ya tenías la cerveza, la conservas.
4. **F8 → Final → 6** empieza con la cerveza recogida. Tras la repetición y los fuegos artificiales aparecen Elaine y las dos últimas preguntas. Los créditos avanzan automáticamente. Pulsa sobre la imagen o usa **Esc** para adelantar una tarjeta.
5. Con **F9** puedes salir de la partida de prueba. Las partidas de la versión 0.46 guardadas tras la marcha de Elaine se reanudan con la primera pregunta de LeChuck.

**F8 → Final → 5** permite probar los reintentos. Con la semilla inicial el primer viaje acaba en el astillero y el segundo en el gimnasio. Si sales del astillero sin la cerveza, el siguiente viaje te devuelve allí. Con la cerveza puedes resolver el puzle en los cuatro escenarios. La prueba web `python tests/caidas.py` verifica el descenso y el regreso de los controles.

**F8 → Final → 3** inicia la persecución sobre el mapa. En `game/cinematics/vuelo.hpp`, `MapFlight` contiene la trayectoria y el tamaño de cada fotograma. `IslandChase` ordena los cinco vuelos y espera también la salida de los restos de la iglesia. El reloj de reacción sigue en marcha al examinar al rival. La prueba `python tests/caidas.py` comprueba el corte de la frase y los dos rótulos de la persecución.

El campo opcional `@SITE` de la partida guarda la sala, si el rival sigue en su posición inicial y el estado del generador de destinos. Las partidas anteriores se reanudan en el astillero. Las posiciones y los puntos interactivos se definen en `Finale::venue` y los textos en `game/dialogues/desenlace.json`.

## La boda

1. **F8 → Boda → 1** empieza en el muelle de la parte cuatro con la botella. Camina al extremo derecho. Elige una de las cuatro frases y, cuando el fantasma se marche, vuelve a pulsar en el borde derecho.
2. En la calle baja acércate al espectro. Puedes responder **3** para pasar directamente o probar **1 → 1 → 2 → 1 → 2 → 1** para oír el interrogatorio. Tras el encuentro, pulsa en el arco bajo el reloj. Espera al cambio de calle antes de seguir.
3. En la calle alta, abre la puerta de la iglesia entre las dos vidrieras de colores y entra. **F8 → Boda → 5** permite empezar aquí.
4. Escucha la ceremonia o pulsa **Esc**. Después tienes unos diez segundos para elegir una de cuatro frases. Si dejas pasar el tiempo, la escena sigue igualmente. **F8 → Boda → 6** abre directamente la ceremonia.
5. Responde a LeChuck. Cuando aparezca Elaine, puedes preguntar por su fuga y por el vestido. Cuando Elaine se marche vuelve a hablar con LeChuck. Puedes guardar mientras eliges tu respuesta.

Los encuentros guardan su estado en la misma partida. En el modo de prueba la ranura es temporal y **F9** restaura la partida normal.

## Regreso a Mêlée

En **F8 → Raíz → 6**, avanza el saludo y elige **3 → 1 → 1 → 1**. Espera a que lleguen los tres tripulantes. Si Bob sigue allí, puedes escuchar su conversación o interrumpirla al elegir una respuesta. Preguntar por Bob antes de hablar de la cabeza cambia la reacción de la tripulación.

Elige **1** para viajar. Durante la salida, **Esc** salta al rótulo de la parte cuatro. El tema 107 dura unos 10,6 segundos. Otra pulsación salta el rótulo. Cuando termine la narración podrás recorrer el muelle y guardar o cargar allí. La botella y los doblones que conserves aparecen en el inventario. La salida de la derecha lleva al pueblo.

Las partidas de 0.44 guardadas en el acantilado después de la despedida se reanudan con la entrada de la tripulación. El viaje con Herman se puede probar con el estado de pérdida del barco desde depuración. Falta activar esa pérdida durante la aventura.

### Retrato y respuestas finales

En `game/cinematics/retrato.hpp`, la sala 89 usa una copia de la paleta. Los índices 10, 3 y 11 cambian en los fuegos artificiales y recuperan los tonos 6, 12 y 7 entre destellos. Cuando se carga el plano siguiente se usa su propia paleta. Los gestos 283 a 289 se coordinan en `game/cinematics/desenlace.hpp` con las páginas de diálogo.

El primer menú acepta las teclas 1 y 2 o pulsaciones en las franjas de altura 171–180 y 181–190. En el segundo, las franjas 161–170 y 171–180 eligen la primera respuesta. Las dos siguientes eligen la segunda y la tercera. La segunda línea de la primera respuesta conserva al pulsarla la variante original de texto `end0535`. El teclado usa las teclas 1 a 3.

Con el servidor web en 8138, `python tests/retrato.py` comprueba la escena en Chromium. La prueba nativa de isla recorre las coordenadas verticales de ambos menús y las tres ramas de la última pregunta.

### Música de las preguntas y los créditos

El reloj musical arranca al comenzar la página `end0110`. La introducción 117 ocupa 1.976 pasos del juego. A continuación suena el bucle 118. La marca opcional `@CUE` de los guardados de las dos preguntas expresa el tiempo desde el inicio en pasos de 1/30 de segundo. Las partidas anteriores sin esa marca empiezan en la introducción.

El sintetizador reconstruye las voces activas y sus envolventes en la posición solicitada. Cada paso corresponde a 1.470 muestras a 44.100 Hz. En el bucle se usa la posición dentro de la vuelta actual. Una nota que siga decayendo desde la vuelta anterior puede sonar diferente al recargar. Silenciar en las preguntas deja avanzar el reloj. Al reactivar el sonido se aplica la posición actual.

Los créditos empiezan con 15 pasos en negro. Al llegar al título se activa el tema 100, que continúa mientras se repite el aviso final. La duración visible del aviso se edita en la última tarjeta de `game/creditos.json`. La pausa posterior dura 60 pasos.

`python tests/audio_retrato.py` verifica en Chromium la música de la escena, el silencio y la vuelta al primer menú al cargar desde el segundo en modo debug con el servidor en el puerto 8138.

### Fuegos artificiales

Desde **F8 → Final → 6**, avanza hasta el cielo nocturno. El traje 113 muestra las acciones 6 y 7 en la primera posición, la 9 con paleta verde en la segunda y la 8 con los colores originales en la tercera. Después, la posición horizontal se calcula sumando dos valores aleatorios entre 0 y 160. Es más probable ver fuegos cerca del centro.

En `game/cinematics/fuegos.hpp`, `SkyShow` cuenta once pasos por figura y espera entre 15 y 30 pasos antes de la siguiente. La semilla fija permite repetir las pruebas. Los efectos 17 a 20 se activan al empezar el estallido. Durante el reencuentro y el plano de Stan solo se oye el sonido. Los créditos detienen la secuencia.

Con la web en el puerto 8138, `python tests/fuegos.py` compara los fotogramas del cielo con el atlas de sprites. La prueba nativa de isla comprueba las posiciones iniciales, los límites del sorteo y la continuidad de los efectos durante los diálogos.

## La llave y la raíz vudú

**F8 → Capitán** abre seis puntos con los objetos necesarios, incluida la jarra. En una partida normal puedes hacer primero el puzle de la pluma o visitar al capitán antes de bajar por la escotilla.

1. Abre la puerta izquierda de cubierta y entra. Si intentas coger la llave, el capitán oye el ruido. Usa la brújula magnética de Stan con la llave de la pared. También puedes pulsar **Usar**, la llave y luego la brújula.
2. Vuelve a cubierta, baja por la escotilla y cruza el dormitorio. Usa la llave fantasma con la escotilla del suelo en la bodega. Pulsa en la abertura.
3. Usa la jarra de grog con el plato. Cuando la rata deje libre el paso, coge manteca de la tinaja derecha. Vuelve a cubierta por las escaleras.
4. Usa la manteca con la puerta derecha. Ábrela, entra y coge las herramientas de la pared junto al guardia dormido.
5. Regresa a la bodega de los pollos. Usa las herramientas en el cajón reluciente. Cuando termine la animación pulsa **Mirar** en el cajón abierto para recoger la raíz vudú.

Puedes guardar entre acciones. El efecto de sonido del cajón, los ronquidos y algunos tiempos y gestos siguen pendientes de ajuste. Falta continuar la historia al salir con la raíz.

### El mono de la jungla

En la playa coge el plátano que hay junto a la palmera. Camina hacia la jungla y pulsa en el mono que se mueve cerca de la costa sur. Si usas ratón, aparece su nombre al pasar por encima. Para entrar directamente al claro con un plátano pulsa **F8 → Isla → 5**.

Usa **Mirar** sobre el mono. Para alimentarlo elige **Dar**, pulsa el plátano en el inventario y luego al mono. Cuando está trepando hay que esperar a que vuelva al suelo. Si le ofreces la brújula, por ejemplo, Guybrush la conserva. Puedes salir por cualquiera de los lados del claro.

En la versión 0.53.0 puedes probar el seguimiento con **F8 → Isla → 5**. Dale el plátano, sal a la derecha y camina un poco hacia el oeste. El mono te acompañará. Si sigues alejándote del claro sin completar las cinco entregas, regresará a su zona habitual. Puedes guardar y cargar durante el trayecto. Para probar el seguimiento completo en esa misma partida de depuración, usa **I → 3 → F8** después de entregar el primer plátano. Dale los cuatro restantes. Al salir, dirígete al norte y luego al este hasta la explanada. Allí el mono aparece unos instantes después de Guybrush.

La prueba nativa de este recorrido prepara el evento de caída de fruta en la playa. La recogida, el viaje al poblado, la fuga, la vuelta en barca, las cinco entregas y la llegada a la explanada pasan por los controles del juego. En Chromium se puede repetir la prueba de seguimiento breve con `python tests/seguimiento.py`.

Si llevas varios plátanos, pulsa el grupo con **Ir a** para ver cada uno y su procedencia. Hay tres posiciones de la playa y dos de la aldea. Las posiciones vacías corresponden a fruta que aún no has recogido o que ya entregaste. Pulsa con el botón derecho para examinar una unidad. En el claro, elige **Dar**, una fila y el mono. También puedes usar **Dar** sobre el grupo para entregar la primera unidad disponible. **Volver** cierra el detalle.

Desde 0.62.201 el campo opcional `TREE` del claro conserva la actividad del mono, el paso de la trepa, la pausa, la orientación, la pose, el reloj del traje y la ruta pendiente. Las partidas anteriores conservan la posición y el seguimiento, sin información sobre la fase de la trepa. Las versiones anteriores no reconocen `TREE`.

Desde 0.62.200 el bloque opcional `ROAM` conserva la espera, la orientación y los puntos restantes del camino del mono en la jungla mientras no sigue al protagonista. El valor −1 indica que debe sortear la espera al llegar. Las partidas sin este bloque conservan la posición. El contador de saludos en `RIVER` admite los 16 bits de la variable original. Las versiones anteriores pueden rechazar partidas con `ROAM` o con más de ocho saludos.

El campo opcional `GIVEN` conserva las unidades entregadas según el orden 273, 274, 275, 298 y 299. Si solo existe el contador antiguo, se asignan las entregas a los primeros plátanos recogidos en ese orden. El formato anterior no permite saber qué unidad se eligió.

En el poblado hay dos plátanos además de los tres de la playa. Para probar el encuentro completo, los cuatro adicionales se pueden añadir para pruebas con **I → 3 → F8** después de saltar. Solo se pueden añadir una vez por sesión de prueba en ese destino. El mono cambia de respuesta después del segundo y el quinto plátano. Tras comer cinco, sigue al personaje en el mapa sur.

El guardado ISLA 23 en las salas 20, 2 y 21 incluye el plátano recogido y un bloque MONO con las entregas, la fruta adicional, el punto de regreso, el aspecto del claro y las posiciones del mono. Los guardados anteriores de playa y mapa se aceptan sin este bloque. Se reinicia el ciclo de animación al cargar. No se puede guardar durante la visita, un diálogo o una acción pendiente. Los demás registros conservan el formato previo. La transición normal desde el barco, los demás usos de los objetos de la isla, la obtención normal de los demás plátanos, los otros destinos y el seguimiento entre mapas siguen pendientes.

Desde el menú inicial pulsa **→ → 5** para probar la receta. Los saltos crean partidas de prueba con inventario y progreso preparados. El indicador **DBG F8** abre el selector al tocarlo. F8 o Esc cierran el menú sin cambiar de escena. **R** repite el último destino elegido. **F9** o **Volver a mi partida** recuperan la sesión anterior al primer salto, incluso durante una conversación.

En debug, Guardar y Cargar (F2 y F4) usan una ranura temporal en memoria que se borra al volver o cerrar el juego. Guarda la partida normal antes de recargar la página o cerrar la ventana si quieres conservarla. Los destinos están definidos en [game/debug.hpp](../game/debug.hpp) y el menú en [game/debug_menu.hpp](../game/debug_menu.hpp). Para verificar la web con el servidor en el puerto 8138, ejecuta `python tests/debug.py` con Playwright y Chromium.

## Inicio

## Controles

Pulsa **Esc** durante la presentación para pasar al título de la primera parte. Otro **Esc** lleva al muelle. Si esperas a que termine el saludo, verás el mismo título al bajar las escaleras. Para explorar el mirador antes de bajar, pulsa **V** durante la presentación. [Guion y tiempos de la entrada](../research/presentacion.md).

Para hablar con el vigía, usa el panel de acciones. Selecciona «Hablar a» y pulsa sobre el vigía, o usa el clic derecho. En el menú de conversación elige una frase con el ratón o con su número. Clic e Intro avanzan el diálogo. En el muelle, pulsa cerca de los márgenes para caminar y desplazar la cámara. «Mirar» sobre el cartel permite leerlo. Puedes abrir y cerrar la puerta del bar. Pulsa sobre el barranco de la izquierda para regresar. Con la puerta abierta, pulsa de nuevo con «Ir a». En el bar, pulsa en la cortina o en la franja de suelo justo debajo para pasar de una mitad a la otra. Al salir por primera vez se muestra la historia del barco. Intro avanza los textos y Esc salta la secuencia. Para entrar en la calle, camina hasta el extremo derecho del muelle y pulsa sobre el arco.

### El encargado del arco

Después de las tres pruebas, vuelve a la calle alta e intenta atravesar el arco hacia la mansión. Puedes preguntar por el saqueo, marcharte o reservar. Vuelve a hablar con el encargado para oír la respuesta correspondiente. El campo opcional `RESERVE` conserva lo que sabes del saqueo, si ya te preguntaron por la reserva y si la aceptaste. Para guardar, espera a que termine el cruce o el diálogo.

### Los Hombres de Baja Moral

En **F8**, selecciona **4** en la primera pestaña. Haz clic derecho en el grupo de la izquierda. Pregunta por el mapa y elige la última opción cuando te ofrezcan las actas. Recibirás el documento y dos doblones. Si rechazas la primera oferta, vuelve a hablar con ellos para negociar. Para leerlo, pulsa **Objetos >** y **actas** en la parte superior derecha. Si llevas el Manual de Estilo, elige **Usar**, pulsa sobre el manual y luego sobre las actas.

Acércate a la rata y pasa el puntero por encima. Retíralo después de cada aviso y vuelve a acercarlo. La quinta vez la rata huye y el grupo recuerda lo ocurrido. Puedes guardar al terminar la reacción. El campo opcional `GANG` conserva los temas de conversación, las actas y el contador de avisos. [Guiones de la calle baja](../research/piratas.md).

### Transeúntes de las dos calles

En la calle baja camina hacia la derecha y espera con la cámara quieta cerca del vendedor de mapas. Cada 13 a 17 segundos puede aparecer «¡Braaak!» sobre él si está libre. Al hablar con él, las respuestas de la conversación tienen prioridad.

Pulsa **F8** y **4** en la primera pestaña. Deja quieta la cámara unos segundos. En la primera visita el peatón baja las escaleras del fondo, cruza la calle y se aleja hacia el arco del muelle. Puedes seguir caminando mientras pasa. El siguiente recorrido se programa entre 10 y 16 segundos después. Al salir de la calle o completar las tres pruebas se retiran los peatones.

El [recorrido](../game/rooms/transeuntes.hpp) elige seis posibles entradas y siete destinos, sin repetir la entrada como destino. La puerta de la tienda se puede usar como salida. Las aperturas temporales se dibujan independientemente del estado que haya dejado el jugador. [El vestuario](../game/rooms/vestuario.hpp) usa cinco variantes de `assets/animations/0018.json` y la hoja `assets/sprites/0018.png`. Cada actor conserva sus propios colores.

Para observar la calle alta, sube por las escaleras del fondo de la calle baja. En la primera visita, espera unos seis segundos junto a la tienda. El primer transeúnte sale de ella y entra en la iglesia. Los siguientes recorridos empiezan cada 6 a 9 segundos. Los accesos incluyen la cárcel, el arco oriental y el extremo occidental. El paso del callejón queda reservado hasta que Guybrush conoce a quien lo llama.

Camina hacia la izquierda desde la tienda y pulsa sobre el [arco de piedra](../research/arco.md) junto a la cárcel. La cámara sigue el cruce hasta el jardín y se detiene el tránsito. Pulsa en el arco de la derecha para volver al pueblo y reanudar los recorridos. Las puertas se abren al paso de los peatones y vuelven al estado que dejó el jugador. Para entrar en la iglesia o la tienda, abre la puerta con **Abrir** si la habías dejado cerrada.

Las partidas en la calle añaden `TRAFFIC` con una semilla y el número de pasos desde el comienzo de un ciclo reciente. Al cargar se reproducen menos de 4800 pasos de los peatones en la calle baja y menos de 2700 en la alta, sin avanzar el reloj del jugador ni cambiar las luces. Las partidas anteriores empiezan un ciclo nuevo. Los tiempos de entrada y salida y las pausas de los diálogos quedan pendientes de contraste con la edición original. [Guiones y límites](../research/transeuntes.md).

### Cartel electoral del muelle

Usa **Mirar** o pulsa con el botón derecho en el cartel a la izquierda del punto de llegada. Al principio aparecen el anuncio y el lema. Si Mancomb ya te habló del pirata que se enamoró de Elaine, Guybrush comenta la historia y usa el nombre de LeChuck cuando lo conoce. Tras conseguir el ídolo cambia el comentario. Si has recibido la carta o has oído la noticia del cocinero, Guybrush promete rescatarla.

En el editor de diálogos, elige el guion del muelle. Las claves `posterElection`, `posterPirate`, `posterChuck`, `posterLove` y `posterRescue` contienen los textos. La partida guarda la noticia sin carta con la marca opcional `NEWS`. Consulta el [orden de las condiciones](../research/cartel.md).

### El vigía después de las tres pruebas

Al completar las tres pruebas, el vigía sale del mirador. Vuelve una vez que has visto partir el barco y recibido la carta. Para probar la conversación con F8 elige la segunda pestaña y pulsa 2 para empezar junto a Carla. Sal por la izquierda y elige el puesto de vigía en el mapa. Haz clic derecho en el vigía. Guybrush pregunta por la gobernadora. Cuando termine la respuesta, guarda y carga la partida y vuelve a hablar con él. Esta vez responde directamente, sin repetir la pregunta ni abrir el menú habitual.

En el editor de diálogos, selecciona **Mirador · Vigía**. Las tres claves de esta conversación son `askGovernor`, `lostGovernor` y `alreadyAnswered`. Consulta la [correspondencia con los guiones del mirador y el muelle](../research/vigia.md).

### Seguir al tendero

Pregunta por la maestra en la tienda. Cuando el tendero salga, abre la puerta, sal a la calle alta y pulsa en el arco de la derecha. Sigue al tendero hasta el muelle y después al cruce del bosque. En el claro de las flores amarillas toma la salida del fondo. Durante el seguimiento se puede usar esa salida sin mapa. Si llegas al barranco a tiempo, el tendero acciona el cartel.

La tabla `store::Trail::legs` en `game/rooms/seguimiento.hpp` define las doce etapas de SC 64. Cada una espera la llegada del jugador durante 30 segundos, salvo el muelle y el mapa, donde espera 60. El plano general usa el traje 3 y el resto de salas usa el 28. La música 114 se activa al ir al arco 442. Elegir otro destino en la calle alta la interrumpe.

Las marcas opcionales `@THEME`, `@CROSS` y `@TRAIL` guardan la música, el cruce del barranco y los contadores de la etapa. Al cargar se vuelve a calcular la ruta y se reproducen los pasos transcurridos. La prueba nativa de pueblo recorre la tabla y comprueba la reconstrucción en cada paso. Con la web en el puerto 8138, `python tests/tendero.py` prueba la salida desde la tienda.

### La visita a casa de Carla

Al entrar en la sala 61 con el seguimiento activo, Guybrush se acerca al escondite y espera al tendero. La sala 44 muestra el encuentro. Un clic adelanta una página. Escape permite saltar el encuentro después del comentario de Guybrush y de la llegada del tendero.

La secuencia está en `game/rooms/visita.hpp` y los textos en `game/dialogues/carla.json`. La marca opcional `@VISIT` se guarda al haber completado los dos saludos. Es independiente del primer diálogo personal de Guybrush con Carla. Al regresar al exterior ya se puede caminar. La cámara mantiene el encuadre durante los 60 pasos de la despedida. Para guardar hay que esperar a que termine.

La prueba nativa de pueblo recorre las dos conversaciones y la interrupción temprana. `python tests/visita.py` adelanta el recorrido del tendero hasta la casa, reconoce los dos fondos en Chromium y comprueba la vuelta al exterior tras recargar.

### Atajo a la residencia

Visita la casa de Carla y regresa al mapa. Al pasar el ratón por el extremo del camino situado al norte del cruce aparece el nombre del destino. Pulsa allí para subir por el sendero. Si el tendero sigue de camino, la visita continúa en la casa.

`island::HousePath` utiliza una copia del mapa con las áreas 43 a 45 abiertas solo durante la marcha automática. El regreso desde el tesoro empieza más abajo y no descubre la casa. La marca `@HOUSE` conserva el descubrimiento cuando Guybrush aún no conoce a Carla. Al cargar partidas antiguas también se reconoce la casa por la sala actual, una presentación previa o la visita del tendero. La prueba `python tests/atajo.py` comprueba la etiqueta y el acceso tras recargar en la web local.

### Taberna

En `game/rooms/pueblo.hpp`, `Town::Diners` guarda una postura por mesa. El modo rápido elige entre nueve grupos cada 12 a 21 pasos. Los grupos 344, 350, 356 y 365 alternan entre dos extremos. Los cinco restantes hacen un recorrido de seis imágenes. Para comprobar los gestos sobre el lienzo usa `python tests/comensales.py` con la web en el puerto 8138.

Durante la ida, `Service::watchTable` compara la posición de Guybrush con el punto de llegada de la ruta. Si ambos ejes difieren en menos de cinco píxeles, vuelve a sortear el destino sin desplazar al cocinero. Las partidas con desvíos añaden `@DETOUR` seguido de las coordenadas y la orientación al iniciar la última ruta. El tiempo de marcha cuenta desde ese cambio. Las partidas anteriores se reproducen desde la cocina.

### Colores de sala

Pulsa **F8 → C → F8** para probar los cambios de color del modo 4. También puedes pulsar el botón **C VGA** de la esquina superior izquierda del menú. Repite la operación para volver a VGA. El ajuste es global durante la sesión, incluso tras volver de una prueba con F9. No se guarda en la partida. Si activaste una prueba de color local, desactívala también para volver a los colores habituales de esa sala.

Cada clave de `game/colores_modo4.json` identifica una sala. Cada par `[origen, destino]` indica qué color de la paleta se usa para los píxeles del índice de destino. Por ejemplo, `[5, 8]` dibuja el índice 8 con la tinta 5. Se usan índices de 0 a 15. El compilador aplica las sustituciones en orden y añade las de 0215 a las de 0058 solo en ese claro. Los actores y el texto mantienen sus propios colores. La opción permite inspeccionar estas sustituciones sobre los recursos VGA.

Para probar los colores del primer plano de Carla, pulsa **F8 → Equipo → 2** y después **F8 → I → 7 → F8**. Camina hacia la derecha y elige **Hablar a** sobre Carla. La opción de depuración modifica el fondo y los ojos de la sala 62. El texto sigue en verde. Puedes alternar el ajuste sin salir del retrato. F9 recupera la partida anterior.

En `Screen::speech`, `TextAnchor::Top` sitúa la primera línea en la coordenada vertical dada. El saludo usa (240, 8). El resto de los diálogos conserva por defecto la referencia al borde inferior.

Para ensayar la entrega de la carta pulsa **F8 → Equipo → 2**. Camina hacia la derecha hasta la casa. Cambia la página de inventario, elige **Dar**, selecciona la carta y pulsa sobre Carla. También puedes hablarle del secuestro. La entrega directa añade la pregunta «¿Qué es esto?» antes de la reacción. El inventario conserva la carta en ambos casos.

La secuencia de la edición con disco duro está en `game/rooms/carla.hpp`. `Visit::noteStep` controla la lectura y la salida con relojes independientes de la duración del texto. Un clic adelanta la página actual. Esc salta a la salida y otro Esc permite terminarla.

En **F8 → Mêlée → 3**, habla con Esteban. Durante su primer plano pulsa **F8 → I → 7 → F8** para superponer el objeto 897. Repite el atajo para retirarlo. Si preguntas antes a Mancomb por la Gobernadora, podrás pedirle a Esteban que cuente la historia de LeChuck. La [capa de prueba](../research/retratos.md#qué-hace-ls-202-con-897) desaparece al terminar la frase de la cena.

Para probar el retrato del vendedor, pulsa **F8** y selecciona **Mêlée → 3**. Antes de hablar con él, pulsa **F8 → I → 7 → F8** para alternar los cambios de paleta del modo 4 en la sala 82. Este ajuste solo afecta a la imagen del retrato y deja intactas las tintas de los textos.

Mientras ves el retrato del vendedor, la misma combinación activa o desactiva LS 201. Aparece un rectángulo negro en la parte inferior del retrato. Los dos objetos son visualmente idénticos. Abre **F8 → I** para ver el número del objeto activo en la séptima fila. Al cerrar la conversación se detiene la prueba. **F9** vuelve a la partida anterior.

En la primera mitad del bar usa clic derecho o «Hablar a» sobre Mancomb, Esteban, el vendedor y el perro. En la otra mitad, habla con los tres piratas de la mesa y elige «Quiero ser un pirata». Pulsa un número o haz clic en la frase. Intro o clic avanza una página. Esc salta las páginas restantes de la respuesta en curso. Si ya hay opciones en pantalla, Esc cierra la conversación. Para guardar, termina de hablar y espera a que el personaje se detenga.

En la calle usa «Abrir» en las puertas pequeñas para atravesar los pasadizos. Prueba «Mirar» sobre el reloj antes y después de volver por el arco del muelle. El arco bajo el reloj lleva a la calle alta. La tienda vudú se abre desde la puerta que hay a la derecha del reloj. El indicador «Diálogo pendiente» señala conversaciones aún sin portar.

En la mitad derecha del bar, espera a que el cocinero salga y cruce la cortina. Mientras está en el otro lado, camina hacia la puerta abierta de la cocina. Guybrush cruzará el umbral y desaparecerá detrás de la pared. Al terminar el cruce podrás volver a dar órdenes y guardar. Con «Coger» (P) puedes recoger la carne y la cacerola. Para cocinar, pulsa en la carne del inventario y luego sobre el estofado. Vuelve a usar «Coger» sobre la olla. Abre la puerta trasera y camina sobre el extremo del tablón. La primera vez que pases de la olla hacia la puerta trasera, la gaviota entrará por la derecha y se posará junto al pescado. Si vuelves sin haberlo recogido, la encontrarás ya posada. Cuando la [gaviota](../research/gaviota.md) salte, pulsa **P** y selecciona el pescado. Los dos primeros vuelos son breves. El tercero da más tiempo y los dos siguientes añaden desvíos. Si el pescado sigue ahí tras el quinto salto, se repiten los vuelos tercero, cuarto y quinto. Puedes guardar entre intentos. Tras coger el pescado, quédate en la cocina para ver al ave buscarlo y marcharse.

Tras recoger el pescado, vuelve a pisar el extremo del tablón. Guybrush comentará que está enganchado.

Para preparar [cocido picante](../research/estofado.md), selecciona el pétalo del bosque y pulsa en la olla. Puedes añadirlo antes o después de poner un ingrediente. Usa **Coger** para sacar la ración y cerrar el diálogo antes de añadir la siguiente. La olla conserva el condimento al guardar y cargar. La carne y el pescado se cuecen por separado. Pulsa **Empujar** o **Tirar** sobre la olla para comprobar si hierve.

Si aplicas el pétalo al pescado, aparecerá «pescado condimentado» hasta que lo extraigas de la olla. La cocción cambia el nombre a «estofado de pescado». Aplicar el pétalo después de cocinar invierte el orden de los nombres. El campo opcional `TOPPING` conserva el último cambio de nombre y `SPICE` recuerda si condimentaste la olla.

En la cocina se oye un burbujeo intermitente incluso cuando el indicador web muestra «Sin música en esta escena». El botón de silencio afecta tanto a la música como a los efectos. El burbujeo se corta durante el vertido del barril y vuelve al terminar.

En el mirador, pulsa sobre el camino que atraviesa el arco de piedra de la derecha. El mapa muestra el nombre de cada destino al pasar el ratón. El pueblo conduce al muelle. El puesto de vigía lleva al mirador. Elige la explanada para llegar al circo y camina hacia la izquierda para descubrir la carpa. Elige la costa o la isla pequeña para ver el poste y el cable. Pulsa sobre el poste para subir y otra vez para bajar. Las salidas sin implementar muestran un número de sala pendiente. El cruce conduce a la primera bifurcación del bosque.

Los dos banderines del claro conservan el fotograma y el tiempo restante al cargar partida. Al entrar de nuevo en el claro empiezan desde la primera imagen. En `game/dialogues/circo.json`, `tentLook` contiene la descripción de la carpa y `tentPaid` la respuesta tras cobrar.

### Cómo conseguir y leer el mapa del tesoro

1. Coge la cacerola en la cocina. Regresa por el muelle hasta el mirador y elige la explanada en el mapa de la isla. Entra por la abertura de la carpa. Para interrumpir la discusión, pulsa una frase o una de las teclas 1 a 5. Las opciones se iluminan al apuntar al texto. El espacio vacío a la derecha permite mover el ratón sin seleccionar una frase.
2. Interrumpe a los hermanos. Puedes pedir el precio con 2 y aceptar con 1. Cuando pregunten por el casco, responde con 2. Usa la cacerola con U o dásela a uno de ellos con G. Al terminar el número, responde a la pregunta. La cacerola desaparece y recibes 478 doblones una sola vez.
3. Sal por la derecha de la explanada, vuelve al pueblo y cruza el arco del muelle. Habla con el ciudadano. La primera vez elige 4 y luego 2 para pagar 100. Pulsa sobre el mapa del inventario y avanza el comentario inicial. Cierra el pergamino con un clic o Esc.
4. Edita el espectáculo en `game/rooms/circo.hpp` y la venta en `game/dialogues/vendedor.hpp`. Los textos correspondientes se encuentran en `game/dialogues/circo.json` y `game/dialogues/vendedor.json`. Conserva la variable `{pago}` para mostrar el importe.

### Comprar la pala

Desde el interior de la tienda, pulsa **U** y después la puerta para abrirla o cerrarla. Espera a que Guybrush termine el gesto antes de guardar. La tienda vudú utiliza la misma animación. El mostrador delimita el área que puede recorrer Guybrush y el tendero tiene su propio recorrido detrás de él.

Tras comprar el mapa, vuelve a la izquierda por la calle y entra por el arco que hay bajo el reloj. En la calle alta abre la puerta de la tienda, a la izquierda del arco por el que acabas de llegar. Pulsa de nuevo para entrar. En el interior se ve una escalera que sube al altillo.

Pulsa P y selecciona la pala apoyada a la izquierda de la caja fuerte. El tendero te detendrá si intentas salir sin pagar. Habla con él con clic derecho. Pregunta por la pala, elige «¿Cuánto cuesta?» y luego «Me la llevo». La pala cuesta 75 y quedan 303 doblones si has cobrado el circo y comprado el mapa. También puedes devolverla o comprar la espada por 100. Para volver, atraviesa la puerta de la izquierda y el arco del extremo derecho de la calle alta.

### La caja fuerte

Tras comprar la espada, pregunta al tendero con quién puedes practicar o por la Sword Master. Cuando salga podrás usar la manija de la caja del piso superior. Pulsa **Y** para tirar o **S** para empujar y haz clic en la manija una vez por giro. El clic derecho repite la última dirección. La combinación tiene cuatro tramos de uno a cuatro giros, empezando por tirar y alternando la dirección. Cinco giros seguidos en la misma dirección reinician el mecanismo al superar el cuarto. Si aciertas, abre **Objetos >** y pulsa **nota** en la esquina inferior izquierda para leer la carta. La campanilla del mostrador permite llamar al tendero.

La primera apertura entrega una sola nota. La prueba de navegador `python tests/credito.py` comienza con el tendero ausente y una combinación conocida. La prueba del astillero recorre también la petición de financiación.

### Zarpar y leer el diario

Tras comprar el barco y reclutar a Carla, Otis y Meathook, baja por las escaleras del mirador o elige el pueblo en el mapa. En el muelle, pulsa sobre una respuesta o usa las teclas 1 a 4. Esc permite acortar la escena y mantiene las decisiones. La travesía termina con la discusión en cubierta y la llegada al camarote.

1. Abre el cajón bajo el escritorio. Elige **Mirar** y pulsa en el cajón abierto. El libro aparece debajo de los folletos.
2. Pulsa en el libro para leer el diario y obtener el marcapágina. Avanza con clics o termina con Esc.
3. Usa **Coger** en la pluma y luego en el tintero. **Objetos >** cambia de página.
4. Sal por la izquierda para volver a cubierta. Para regresar, pulsa en la puerta abierta a la izquierda de la tripulación.

## Encontrar la receta

1. Desde cubierta, pulsa la escotilla situada a la derecha de la puerta del camarote. En el entrepuente, la puerta de la izquierda de la escalera lleva a la cocina. La escotilla del suelo baja a la bodega.
2. En la cocina, abre el armario de la izquierda. Usa **Coger** sobre los cereales y luego **Abrir** sobre la caja del inventario. También se puede abrir directamente en el estante. Guybrush encuentra un premio. **Mirar** revela la pequeña llave.
3. Vuelve por las dos escaleras al camarote. Selecciona **Usar**, pulsa el premio o la llave y después el armario de la derecha. Si has cargado una partida, pulsa **Objetos >** tres veces para ver el premio.
4. Usa **Coger** sobre el baúl que hay dentro del armario. Guybrush lo deja en el centro de la sala. Ábrelo y usa **Mirar**. En el inventario aparecen el papel y la canela. Pulsa el papel para leer la receta y haz clic para cerrarla.
5. Puedes recoger la bandera subiendo por la escala de cuerda desde cubierta. En la bodega abre y examina el baúl del extremo derecho para obtener vino. La cacerola pequeña está en la cocina, debajo del armario. Estos tres objetos aparecen en la quinta página.

En la cocina del barco, elige **Usar**, selecciona un ingrediente del inventario y pulsa sobre la olla. La receta contabiliza ocho grupos en cualquier orden. Puedes guardar entre aportaciones mientras el personaje esté quieto. Al añadir el último ingrediente se ocultan los verbos. Cuando vuelvan a aparecer, pulsa para despertar. Mientras Guybrush se levanta, los verbos permanecen visibles y el teclado no cambia la acción. Tras su comentario, vuelve a cubierta para avistar la isla.

En `game/puzzles/sopa.hpp`, `PassageScene::hidesVerbs` identifica el modo 1 durante la escena de la receta y el avistamiento. `waking` identifica el modo 2 durante el despertar. LS 202 espera 15 pasos antes del primer ronquido. Al terminar el mensaje espera entre 60 y 180 pasos, en incrementos de ocho. Los dos sorteos usan `ScriptRandom` con estado local. Falta comparar su sincronización con los demás guiones de DOS.

Todavía faltan el desembarco, la conversación libre con la tripulación y otras interacciones del barco. Para probar el inicio de la segunda parte con un estado preparado, ejecuta `python tests/viaje.py` con el servidor web en 8138 y Playwright con Chromium instalado.

## Comprar el Mono del Mar

1. Completa las tres pruebas y elige las **luces** al sureste del mapa. Antes de las pruebas hay un cartel en lugar de Stan. Si necesitas salir, pulsa el camino del extremo izquierdo.
2. Dile que no dispones de mucho dinero. Cuando enseñe el Mono del Mar, pregunta si puedes comprarlo a crédito. Reconsidera la compra y dile que quieres pensarlo. Recibes su tarjeta y una brújula.
3. En la tienda de la calle alta pide una carta de crédito y afirma que tienes empleo. Observa los giros de la manija. El tendero repite la combinación después de que contestes a la pregunta sobre el oficio. Pídele que vaya a ver a la Sword Master y abre la caja como se indica arriba.
4. Regresa a las luces. Pide volver a ver el barco barato y ofrece la carta del tendero. Puedes preguntar el precio, quitar extras, hacer ofertas o amagar con marcharte.
5. Una solución comprobada consiste en rechazar los cinco primeros extras y terminar la lista. Ofrece 4.000 doblones, intenta marcharte y acepta seguir hablando. Ofrece 5.000 y repite esa oferta. Stan entrega el barco y consume la carta de crédito. El dinero en efectivo no cambia.
6. Para leer la tarjeta y la brújula, pulsa **Objetos >**, **Jarras >** y **Stan >**. Puedes guardar al terminar la venta o al volver al mapa. La partida conserva los extras, la oferta anterior y las rebajas si sales sin comprar. La salida con la tripulación aún está pendiente.

Con la cámara en el extremo derecho del astillero, pulsa cerca de (310, 111) para subir y de (185, 36) para bajar. Las coordenadas corresponden a la imagen de 320 × 200. La prueba `python tests/pasos_stan.py` recorre ambos accesos y recarga una partida en la zona alta.

Con el astillero libre para explorar, pulsa en el saldo del inventario y después en la máquina de grog. Cada intento consume un doblón y la máquina no entrega bebida. **Empujar** y **Tirar** provocan el mismo ruido sin gastar dinero. También puedes mirar la lista de bebidas, intentar abrirla, encenderla o apagarla. Las respuestas se editan en `game/dialogues/astillero.json`. La prueba `python tests/maquina.py` comprueba el saldo y los banderines con tres encuadres.

La prueba `python tests/astillero.py` utiliza un perfil temporal con las tres pruebas completadas. Fija las cuatro cantidades para poder reproducir los clics y comprueba la visibilidad de la manija en ambas direcciones. El recorrido de `tests/pueblo.cpp` lee los cambios de orientación durante la demostración y los reproduce.

### Recorrer el bosque

En el mapa de la isla, pulsa en el cruce al norte del pueblo. Para ir al fondo, pulsa en el hueco entre árboles en la parte superior de la escena. Para ir a izquierda o derecha, pulsa en el borde correspondiente. Entra por el fondo y usa «Coger» sobre las flores amarillas si quieres guardar un pétalo. Sin un mapa o guía el protagonista se niega a continuar desde este punto. El guía aún no está implementado.

El mapa del inventario se puede consultar sin salir del bosque. La ruta completa es fondo, izquierda, derecha, izquierda, derecha, fondo, derecha, izquierda y fondo. En el claro, camina a la derecha y usa clic derecho para examinar el cartel, la placa y la X. Vuelve por el camino del fondo a la izquierda para regresar al mapa de la isla. Para cavar pulsa en la pala del inventario y luego sobre la X. La cámara se aparta mientras pasan las horas. Cada desplazamiento completo de la excavación cubre 176 píxeles en unos 2,2 segundos. Esc permite saltar la secuencia y recibir la camiseta. Puedes leerla desde el inventario. Vuelve al bar, cruza la cortina y habla con los tres piratas de la mesa. Elige la opción de mostrarles la recompensa para que reconozcan la prueba del tesoro.

Edita la tienda en `game/rooms/tienda.hpp`, la excavación en `game/cinematics/tesoro.hpp` y los textos en `game/dialogues/tienda.json` y `game/dialogues/tesoro.json`. La prueba del tesoro pasa de conseguida a aceptada en `game/dialogues/taberna.hpp`.

Para encontrar el barranco desde el cruce, sigue fondo, fondo, derecha, derecha, izquierda y fondo. Empuja el cartel con S y pulsa en el borde derecho para cruzar. Camina hacia la derecha hasta ver a Carla junto a la puerta.

Los datos de las veinte variantes están en `game/rooms/bosque.json`. Cada una define las capas con posiciones en píxeles, los índices de las zonas transitables y las conexiones con sus puntos de entrada. Las imágenes están en `assets/objects/0058-*.png`. El compilador de recursos genera las rutas locales a partir de las zonas activas. La lógica de las interacciones está en `game/rooms/costa.hpp` y los textos en `game/dialogues/bosque.json`.

### Peaje y escuela de esgrima

1. Coge el pescado en la cocina y compra la espada en la tienda por 100 doblones. Reserva al menos 31 para que aparezca la opción de pago de la clase. El guion recuperado exige más de 30, aunque solo descuenta 30.
2. En el mapa, elige la casa del este. En el puente pulsa G, selecciona el pescado en el inventario y pulsa sobre el duende. Una vez cruzado el puente vuelve a elegir la casa.
3. Pulsa O y selecciona la puerta. Pide entrenar, insiste en que tienes agallas, paga y muestra la espada. Con una partida nueva puedes seguir la primera opción en cada una de las seis decisiones.
4. Contesta las dos preguntas de la clase. Al regresar al exterior puedes guardar. El juego conserva el pago y los dos pares aprendidos. En el mapa aparecen tres viajeros cuando ya has entrenado.

### Duelos en el camino

Pulsa sobre un viajero para que te espere o permanece quieto en un cruce hasta que pase cerca. Elige «Me llamo Guybrush Threepwood» para desafiarlo. Con las teclas 1 a 6 o un clic puedes seleccionar una frase. Usa 7 y 8 o los rótulos inferiores para desplazar la lista. Intro avanza una página y Esc salta la intervención. El marcador muestra tus puntos a la izquierda.

Los viajeros empiezan a aparecer en la cuarta visita al mapa. Antes de aprender esgrima, si ya sabes que necesitas mentas, no las tienes y llevas menos de dos doblones, puedes pedir dinero a un viajero. Termina la conversación para recibir dos doblones. Al guardar en el mapa se conservan las rutas de los viajeros.

Gana quien consiga tres puntos. Escucha insultos nuevos y úsalos en encuentros posteriores para aprender las respuestas de otros piratas. Puedes pedir que repitan o rendirte. Al regresar al mapa se permite volver a guardar. La maestra exige tres victorias.

Rendirse suma una derrota. La primera vez que pierdes por puntos se oye una frase fija, incluso si ya te habías rendido. Las partidas antiguas con derrotas no indican cómo se perdieron y se consideran derrotas por puntos. Los piratas protestan cuando utilizas una frase aprendida de Carla, pero el punto es tuyo.

### La prueba de Carla

Lleva la espada, termina la clase y gana al menos tres duelos. Ve a la casa cruzando el barranco y pulsa sobre Carla. Si rechaza el desafío, su respuesta indica qué falta. Si se retira, sal por el camino de la izquierda y vuelve a entrar desde el bosque.

Carla plantea insultos distintos. Busca entre las respuestas aprendidas la que encaje con cada frase. Ella inicia todos los intercambios, incluso después de un acierto. Gana quien llegue antes a cinco puntos. Si te faltan réplicas, sigue practicando con los viajeros. Tras vencer, termina la conversación y lee «camiseta Carla» en el inventario. En la otra columna puedes conservar a la vez la camiseta del tesoro. Habla con los tres piratas de la mesa de la taberna y elige la opción de presentar la prueba de esgrima.

### Jardín y vestíbulo de la mansión

Desde la calle alta pulsa en el camino de arriba a la izquierda. Los caniches cortan el paso a la puerta. Coge carne en la cocina y el pétalo amarillo en la sala 215 del bosque. Pulsa en uno y después en el otro en el inventario. Puedes hacerlo en ambos órdenes. Selecciona la carne condimentada y pulsa sobre los perros. Si les das carne sin condimentar tendrás que volver a la cocina por otra ración.

Cierra el aviso con Esc. Pulsa O y selecciona la puerta para abrirla. Vuelve a pulsar para entrar. En el vestíbulo puedes mirar el retrato y los libros, recoger el jarrón con P y salir por la izquierda. La segunda puerta de la planta baja conduce al despacho. Ábrela y pulsa otra vez para entrar. El sheriff entra y la escena muestra automáticamente las acciones. Dura aproximadamente 116 segundos y se puede saltar con Esc o clic derecho. Al salir por la planta superior, avanza las dos frases y pulsa **Objetos >** en la fila inferior. Pulsa sobre cada objeto para examinarlo y sobre **< Volver** para recuperar el inventario anterior.

La secuencia de `game/cinematics/despacho.hpp` usa las intervenciones de `game/dialogues/despacho.json`. La habitación cambia de mapa al caer el cuadro. El jarrón puede permanecer sobre la mesa, en el inventario o desaparecer durante la acción. Saltar antes de que el personaje regrese a la mesa conserva su ubicación anterior. La página **Objetos >** permite seleccionar el repelente para entregarlo. Usa **Mirar** para leer su etiqueta.

Los dos robos comparten los [efectos del despacho](../research/despacho.md) en `game/cinematics/ruidos.hpp`. A 60 pasos por segundo, cada desplazamiento espera un segundo, mueve la cámara hasta tres píxeles por paso, mantiene los efectos un segundo más y deja otra pausa antes de la orden siguiente. Las marcas visuales y los sonidos se controlan por separado. Saltar la búsqueda cancela ambos. En el segundo robo, la ventana se rompe a continuación con su propio sonido.

### La cárcel, la lima y el ídolo

Tras el primer robo, selecciona el repelente en **Objetos** y pulsa sobre los barrotes de la celda de la derecha, fuera de la cerradura. La rata se retira al fondo. Puedes repetir la acción, entregar el repelente a Otis o salir y volver para que se reanude el paseo. El marcador opcional `SPRAY` conserva la retirada al cargar una partida en la misma visita. Se elimina al salir o al liberar a la rata. La prueba `python tests/repelente.py` comprueba la respuesta repetida y el intercambio posterior.

Para liberar a Otis puedes **Usar** la jarra sobre él, la puerta o la cerradura. Si eliges **Dar** sobre Otis, Guybrush exclama «¡Uy!» tras el vertido. Incluso dar primero una jarra vacía activa esta reacción para el siguiente intento. Las partidas guardadas conservan el marcador opcional `OFFERED` hasta que Otis sale.

Para cambiar el desenlace, cuéntale antes el secuestro y pídele que se una a la tripulación. Si no hizo la promesa, puedes saltar la despedida con Esc desde la oferta de ayuda. Si la hizo, Esc adelanta el diálogo actual.

Para liberar a la rata, usa una jarra de grog en la celda o su cerradura. Cuando se cierre la puerta, examínala para ver el estado de la cerradura. La prueba `python tests/grog.py` compara las dos fugas desde el mismo punto de la ruta de las jarras.

Para presenciar la visita de Fester, entrega la menta a Otis antes de obtener el quitagrapas en la mansión. Pregunta por el sheriff y elige una de las tres primeras réplicas. La cuarta pide un abogado y termina la charla. Si ya conociste al sheriff en el callejón, Otis reconoce el nombre y pasa directamente a sus sospechas. El salto de depuración «Otis en la cárcel» sitúa la historia después del robo, cuando esta pregunta ya no está disponible.

La prueba `python tests/fester.py` parte de una partida anterior al robo. Comprueba los textos de los tres menús, selecciona el comentario sobre el olor de Otis y recarga la partida tras la salida del sheriff. El campo del pacto admite los sufijos opcionales `:1` para la visita y `:2` para la despedida sin visita. Las partidas anteriores conservan el valor sin sufijo.

1. Desde la calle alta entra por la pequeña entrada a la izquierda de la tienda, en la posición (462, 66) del fondo completo. Habla con el prisionero de la celda izquierda. El primer encuentro habilita una pregunta nueva para el tendero.
2. En la tienda, habla con el tendero y pide un caramelo de menta. Cuesta un doblón. La opción desaparece después de comprar el paquete.
3. Vuelve a la cárcel y pulsa **Objetos >**. Selecciona los caramelos en la última fila y pulsa en el prisionero. Puedes preguntarle su nombre, por la comida o por la lima. Esc avanza el diálogo y, cuando se muestran las opciones, termina la conversación.
4. Selecciona el repelente de ardillas del despacho y pulsa en el preso. Si lo intentas antes de darle la menta, conservas el repelente. Tras el intercambio, el pastel aparece en la misma fila. Usa **Abrir** sobre él para encontrar la lima.
5. Regresa al vestíbulo y pulsa en el agujero que dejó el cuadro. Durante el robo se consumen el manual, los labios de cera y la lima. La segunda secuencia dura unos 46 segundos antes del encuentro. Pulsa Esc para pasar directamente a la rotura de la ventana. Otro Esc salta el aterrizaje. El sheriff aparece después de las tres frases del protagonista. El ídolo se puede examinar desde **Objetos >**. La secuencia continúa con el encuentro de la gobernadora. La salida hacia el muelle y el reconocimiento de la prueba siguen pendientes.

El código está en `game/rooms/carcel.hpp`, `game/rooms/tienda.hpp`, `game/cinematics/idolo.hpp` y la integración de `game/rooms/costa.hpp`. Los textos correspondientes se encuentran en `game/dialogues/carcel.json` y `game/dialogues/tienda.json`.

La lógica está en `game/rooms/mansion.hpp` y en `estateAction` de `game/rooms/costa.hpp`. Los textos se editan en `game/dialogues/mansion.json`. Las cinco pistas de los perros y la composición del aviso están en `game/rooms/caniches.json`.

### El sheriff y la gobernadora

Después del robo, el sheriff avanza desde la escalera. Usa clic para pasar las frases o Esc para llegar a la elección. Responde con el ratón o con las teclas 1 a 5. La explicación afecta a las dos réplicas en el vestíbulo y a una pregunta posterior. Esc durante las réplicas abre directamente el primer plano. Allí hay tres rondas con cuatro opciones cada una. Esc sale del primer plano. Al terminar, vuelve a estar disponible el guardado.

La conversación se controla desde `game/cinematics/gobernadora.hpp`. En `game/dialogues/gobernadora.json` están las frases y las opciones de ambos escenarios. La sala 23 se dibuja durante el diálogo y no es una zona de exploración libre. 
### Del vestíbulo al fondo del mar

La [cuerda y el contador de aire](../research/aire.md) siguen activos mientras el protagonista está atado. La cuerda cambia de lado y de longitud al andar. A los ocho minutos aparece el aviso y desde los nueve cambia el color del personaje. A los diez minutos empieza la animación final. Los seis verbos del panel cambian la selección durante un segundo. **Libro de pistas** muestra el mensaje de la edición original. La prueba `python tests/cuerda.py` compara los movimientos con los sprites. La opción `--aire` acelera el reloj de la pestaña para comprobar la secuencia completa.

En la sala 42 se reproduce la variante con más animación. La superficie recorre las imágenes 587 a 591 de `assets/objects`. Los trajes 61, 62 y 64 de `assets/animations` y `assets/sprites` contienen los peces, el banco y las algas. En `game/cinematics/fauna.hpp` se pueden cambiar los límites de las rutas, las esperas y el tamaño del banco. La prueba `python tests/fauna.py` compara fotogramas de Chromium con esos recursos.

El [tema del muelle](../research/muelle.md) entra al llegar a «Oh, Gobernadora» en el reencuentro o al hacer la promesa tras completar la última prueba bajo el agua. La partitura `assets/music/0117.json` da paso a `0118.json` en bucle. Al volver a la panorámica la música continúa hasta salir del muelle. El guardado recuerda la partitura y la reinicia al cargar. Si saltas el reencuentro antes de la frase, la música no llega a empezar. Para verificar la señal con Chromium, ejecuta `python tests/audio_muelle.py` con la web en el puerto 8138.

Guarda en el vestíbulo antes de abrir la puerta de la izquierda. Pulsa **Abrir** sobre la puerta y elige una de las cuatro respuestas. Bajo el agua puedes examinar el fondo. Elige **Coger** sobre el ídolo amarillo, a la izquierda de Guybrush. Si el sheriff se llevó la espada, Guybrush toma otra antes de subir. El aviso aparece a los ocho minutos de simulación. A los diez, Guybrush se ahoga y puedes recuperar la partida con F4.

Al subir se registra la prueba del robo. Si ya tienes las otras dos pruebas aparece el vigía. En caso contrario viene la gobernadora. Pulsa junto al borde izquierdo o derecho del muelle para volver a la sala 33 y guardar. Al volver por la izquierda, la cámara conserva el encuadre mientras el protagonista esté entre x=160 y x=308. Por la derecha limita el desplazamiento entre x=566 y x=726. El guardado registra la entrada con `DOCK 308` o `DOCK 566` hasta que se sale del intervalo. Las partidas anteriores conservan la cámara libre. Con las tres pruebas superadas, el barco comprado y los tres compañeros reclutados, puedes embarcar desde el arco de la calle baja, desde el mirador o desde el mapa. La secuencia de las salas 83 y 42 se gestiona desde `game/cinematics/muelle.hpp` y `game/dialogues/muelle.json`. El guardado queda desactivado durante la secuencia. Los movimientos, la caída, los tiempos de las frases y el ahogamiento son aproximados. Si esperas 90 segundos bajo el agua, dos paseantes entran en el muelle y conversan. Puedes seguir explorando y recoger el ídolo durante la charla. La conversación se edita en `game/dialogues/muelle.json` con las claves `pierTalk0` a `pierTalk9` y `pierBye0` a `pierBye1`. La prueba `python tests/paseantes.py` espera los 90 segundos en tiempo real. Falta parte de los efectos de la caída.

### El secuestro

Si terminaste el duelo o encontraste el tesoro en último lugar, vuelve al pueblo por el mapa, baja las escaleras del mirador o cruza el arco hacia el muelle. Verás el barco alejarse. Elige una de las cuatro respuestas al vigía. Si tu última prueba fue el ídolo, el vigía explica además por qué la gobernadora estaba sola y Guybrush promete rescatarla.

Al terminar, sal por el borde del muelle. Pulsa **Objetos >** y selecciona **nota** en la segunda fila. Pulsa Intro o haz clic para pasar las cuatro páginas. Puedes volver a leerla. El efecto de lectura y la marcha del barco son aproximados. Quedan la compra del barco y la salida de la isla.

### Reclutar a Carla

Después de recibir la nota del vigía vuelve a la casa de Carla. Si ya se ha metido en casa, sal al mapa y vuelve a entrar. Hay dos rutas.

- Habla con ella y elige «¡Han RAPTADO a la Gobernadora!». Esa opción sigue disponible aunque agotes las otras preguntas.
- Abre **Objetos >**, pulsa **Dar**, selecciona **nota** y haz clic sobre Carla. Ella lee el mensaje y acepta reunirse contigo en el muelle. Conservas la nota.

Puedes saltar la conversación con Esc. Una vez que Carla entra en casa, sal por el camino de la izquierda. Se reproduce la segunda escena de LeChuck. Pulsa Intro para avanzar el texto o Esc para volver al mapa. El motor conserva el reclutamiento y si ya viste la escena. El guion editable está en `game/dialogues/escondrijo.json`. La secuencia aún comparte la música de la primera escena y sus tiempos y movimientos son aproximados.


### Liberar a Otis

Después de recibir la nota, entra en el bar. Hay tres jarras en la mitad izquierda y otras dos junto al cocinero. Usa **Coger** o el botón derecho en cada una. El inventario cambia a la página de jarras. Si la cierras, puedes recuperarla pulsando **Objetos >** y luego **Jarras >**.

Abre la puerta a la derecha del bar, entra y selecciona una jarra y el barril de la izquierda. En cuanto la llenes empieza a corroerse. Para trasvasar el grog, pulsa en la jarra llena y en una vacía. La jarra usada desaparece. El desgaste se acelera en el muelle, la calle y sobre todo la calle alta. Si solo queda chatarra, vuelve al bar a por otra jarra.

En `Coast::arrive`, `previousRoom` guarda la sala lógica de origen. Por ejemplo, la entrada a la taberna distingue la cocina del muelle. `entryObject` identifica la entrada en los claros del bosque y vale cero si la llamada no especifica un objeto. Ambos valores describen la transición y se consumen al entrar. No se necesitan para reanudar una partida detenida en el claro. `clearSentence` descarta la orden pendiente y sus objetos sin quitar nada del inventario.

En el circo, la respuesta afirmativa sobre el casco ocupa dos líneas. Puedes pulsar en cualquiera de ellas, incluso en el espacio a la derecha de la segunda línea hasta donde termina la primera. En el texto editable, el salto y la sangría se conservan en `haveHelmet` de `game/dialogues/circo.json`.

En el puente y el gimnasio puedes pulsar sobre las palabras o usar las teclas numéricas de arriba abajo. La zona de selección abarca el ancho del texto, incluidos los espacios. Las opciones empiezan en la altura 145 y se separan ocho píxeles. La pregunta sobre dónde vive la Sword Master requiere haber oído hablar de ella. La broma sobre la voz del maestro se ofrece una sola vez, aunque elijas otra respuesta.

Si llevas el pollo de goma, puedes ofrecerlo como pago y también enseñarlo cuando te pidan la espada. El maestro te lo devuelve en ambos casos. Puedes volver a ofrecerlo como pago, pero solo enseñarlo como arma una vez por visita. Si te niegas dos veces a mostrar la espada, la puerta se cierra. Al volver, el maestro recuerda que pagaste.

El maestro recibe tu elección seis pasos después de terminar la frase de Guybrush. Un clic adelanta la frase y conserva esa pausa. Escape salta el intercambio y aplica la elección una sola vez.

Durante la clase, cada movimiento de espada solicita seis sonidos separados por tres pasos a 30 Hz. Los veinte intercambios con la máquina duran 12 segundos. La orden de abrir la puerta y la propia puerta dejan libres dos ranuras que pueden reutilizar las órdenes y los golpes. La última demostración mantiene la postura un ciclo adicional. En la ruta de entrenamiento con espada y dinero, los guiones de la conversación dejan libres las ranuras necesarias para este ritmo. Cada menú avanza el generador de azar al mostrar las opciones y cada tres pasos mientras esperas. Por eso dos partidas con las mismas respuestas pueden dar movimientos y sonidos distintos. Si sales antes de pagar, la partida conserva ese estado.

Para probar la puerta del gimnasio, pulsa F8 y elige 5 en Mêlée. En el mapa pulsa F8, I y 7. Cierra el menú con F8. Abre la puerta de la izquierda y pulsa sobre ella para salir. El guardado de depuración conserva la apertura en `@GYMDOOR` hasta volver al mapa. Esta visita simula el pago del puente con el pescado.

Las tres antorchas de la cárcel cambian de imagen por separado. Al guardar se conservan las imágenes, el reloj y los números necesarios para que la secuencia continúe al cargar. Las partidas anteriores a la versión 0.62.68 inician una secuencia nueva.

En la cárcel pulsa en la jarra con grog y luego en el prisionero o en la cerradura de la izquierda. La derecha libera a la rata y consume también el grog. Puedes cambiar la despedida de Otis si hablas con él antes de ir a por las jarras, le cuentas el secuestro y le pides que se una a tu tripulación. Si aún no has visto el escondrijo de LeChuck, la escena aparece al salir tras liberar a Otis.

### Preguntar al cocinero por el saqueo

Al terminar las tres pruebas, pulsa con el botón derecho sobre el cocinero sentado. Elige la segunda pregunta para saber dónde están los piratas. Al hablar después con el encargado del arco podrás mencionar directamente el saqueo. Las otras dos opciones iniciales revelan el secuestro sin adelantar esa noticia.

Después del consejo sobre el rescate puedes preguntar por el barco, invitar al cocinero a acompañarte o pedir una bebida. La respuesta depende de si llevas una jarra en proceso de disolución. Tras preguntar por el barco y por la tripulación, usa **Hablar** para volver a la conversación. La partida conserva los temas y la primera despedida en el campo opcional `KITCHEN`. [Guion y correspondencias](../research/cocinero.md).

### Usar el jarrón en el barril

Antes de entrar al despacho, recoge el jarrón de la mesa del vestíbulo. Vuelve a la cocina del bar y pulsa **Usar** o **U**, selecciona **jarrón** en la fila inferior y pulsa sobre el barril. Si el pollo ocupa esa fila, pulsa **Objetos >** para cambiar de página.

El vertido dura un segundo. Espera a que termine y avanza las dos frases. El jarrón se pierde definitivamente y no aparece una jarra nueva. Si vuelves al despacho, el protagonista omite la salida para buscarlo. Puedes guardar antes de usarlo para comparar [los tres desenlaces](../research/jarron.md).

Queda contrastar la pose al terminar, el ritmo de los vuelos y la duración de las fugas con la versión DOS.

### Visiones de la tienda vudú

LS 201 inicia LS 202 al entrar si la adivina sigue en la tienda. Las posturas 9 y 8 duran 51 ciclos cada una (153 pasos a 30 Hz). Cada postura consume un sorteo de una sola opción. El resultado siempre es cero, pero cambian los registros que también usan los diálogos del vigía y el entrenamiento. Las partidas pueden llevar un sufijo opcional tras el valor de la visión. Guarda la fase de 0 a 305 o −1 si el guion terminó y hay que recordar la visita antes de hablar con la adivina.

Los cuatro menús de LS 210 consumen un sorteo de dos opciones al abrirse y cada tres pasos mientras esperan respuesta. [reloj_adivina.py](../research/reloj_adivina.py) ejecuta LS 202 y cada bucle de respuesta en paralelo durante 104 ciclos de DOS con el intervalo normal. Las pruebas nativas comparan los registros en los ciclos 0, 50, 51 y 102 y comprueban la reanudación tras guardar. Esta comparación empieza en el bucle de espera, sin medir la duración del texto previo.

En la sala 29, `fortune::Shop` intercala acciones temporizadas entre las réplicas. Un clic adelanta el diálogo y deja terminar las acciones. La primera consulta empieza con la vidente presente. Al volver después de las pruebas, el cambio de visibilidad se produce tras dos cuadros verdes. La despedida invierte el cambio. Escape vacía la cola, baja la esfera y conserva el resultado de la consulta. El original distingue varios momentos para cancelar.

Cada movimiento ocupa 24 pasos. Los pulsos azules comienzan en los pasos 6 y 14 contando desde cero. El motor calcula una paleta temporal de 256 entradas con dos colores por cuadro. El índice cero se trata por separado. Entre pulsos y al salir de la secuencia se vuelve a usar la paleta intacta de la sala.

`python research/vudu.py` contrasta las secuencias con el listado. La prueba nativa de isla recorre las tres rutas y comprueba los colores por paso. Con la web en el puerto 8138, `python tests/visiones.py` muestrea el lienzo durante la consulta completa y al interrumpirla.

### Reclutar a Meathook

Al entrar en la casa, LS 206 elige una de las imágenes 491 a 493 cada tres pasos del motor. El índice anterior empieza en cero, así que el primer sorteo descarta 491. Cada repetición consume otro sorteo. El guion se reinicia al regresar del primer plano de la sala 50. La primera apertura permite saltar el [primer plano](../research/meathook.md#primer-plano-y-vuelta-a-la-escena) con Escape. El motor procesa SC 49 antes de LS 200 y vuelve a la casa tras 144 pasos. Las aperturas posteriores omiten el primer plano.

Los seis menús de SC 60 también consumen un sorteo por ciclo de espera. Con el loro a la vista, LS 202 muestra la imagen 490 durante una espera de 50 a 150 unidades y la 486 durante tres ciclos. El bloque opcional `@HOOK` guarda la imagen de fondo, los pasos hasta el cambio y el tiempo del loro, incluidos los nueve pasos de la imagen 486. Al cargar partidas antiguas sin ese bloque se inicia una nueva secuencia.

Para comparar las elecciones de imagen y los dos registros con DOS, ejecutar `python research/reloj_meathook.py build/isla-windows-x64/Release/prueba_isla.exe`. Se prueban 120 ciclos con cada menú y otros 120 con el loro. [La prueba](../research/reloj_meathook.py) inicia las dos tareas juntas y compara cada ciclo. No mide la llegada a la casa ni los desplazamientos durante el reclutamiento. LS 205 espera a que Meathook alcance la manija antes de detener la animación del loro.

Desde (137,140), Meathook recorre 18 ciclos hasta (275,130) para decir «No me lo creo». Aunque se adelante el texto, le quedan cuatro ciclos de marcha hasta el objeto 483. Al llegar se activa la manija durante un ciclo y la puerta desciende de 76 a 100, una fila por ciclo. El motor pide el efecto 7 al activar la manija y en cada posición de la puerta. La siguiente réplica llega tras completar el descenso. Escape permite saltar al desenlace después de «No me lo creo».

El [contraste de la manija](../research/manija_meathook.py) se ejecuta con `python research/manija_meathook.py build/isla-windows-x64/Release/prueba_isla.exe`. Se cotejan la posición y orientación de los 22 ciclos con la rutina de marcha de DOS. El bucle original de la puerta y la prueba nativa comprueban por separado las mismas 25 alturas. Se omite la reproducción del sonido en la sonda de DOS. Queda comparar la transición anterior a (137,140).

[Escape durante el reclutamiento](../research/escape_meathook.py) se comprueba con `python research/escape_meathook.py`. SC 1 asigna la tecla 27. La rutina de DOS en 11AA no encuentra un destino hasta que LS 205 alcanza 0076, después de esperar el mensaje. A partir de ahí, Escape reanuda el guion en 0078 y salta a 04F6. Sin salto hay dos ciclos de espera al terminar la última réplica. Ambas ramas activan los bits 88, 517 y 132 (reclutado, nombre y tatuaje) antes de salir por 596 hacia la sala 48. La sonda ejecuta el registro y la recuperación del salto y las tres escrituras, y verifica la instrucción de salida sin cargar la sala. La prueba web adelanta la réplica con el ratón y comprueba que Escape surta efecto después del cierre de la jaula.

La prueba `python tests/postes.py` verifica la recarga en lo alto del poste, el descenso hacia un punto del suelo y la apertura de la casa desde el otro extremo del cable. Los clics en el fondo solo inician el descenso si la coordenada vertical supera 109 en el poste cercano o 55 en el lejano.

1. Abre la tienda vudú de la calle y entra. Usa **Coger** sobre el pollo de la mesa inferior derecha. Camina hacia el fondo a la derecha para hablar con la adivina. Puedes preguntarle por el pollo o por tu futuro. Sus respuestas dependen de si ya has recibido la nota del secuestro. Regresa a la izquierda, abre la puerta y sal.
2. En el mapa elige la costa. En la primera página del inventario pulsa **pollo**, abajo a la izquierda, y después en el cable. Guybrush sube al poste y cruza. Puedes guardar sobre cualquiera de los postes. Al llegar al pequeño, pulsa con el botón derecho en la casa para bajar, acercarte y abrir la puerta de una vez. Pulsa en la puerta abierta para entrar. También puedes pulsar en el poste para bajar sin caminar.
3. Tras recibir la nota del secuestro, cuéntale a Meathook lo sucedido y elige una de las cuatro propuestas. Cuando termine de retirar las protecciones, abre la puerta pequeña del centro de la jaula. Después del primer plano, selecciona uno de los doce verbos especiales y pulsa sobre el ave. Por ejemplo, **Tocar** se activa con G y **Sentir** con U. El botón derecho también permite abrir la puerta y actuar sobre el ave. Los textos se editan en `birdVerbs` de `game/dialogues/meathook.json`.
4. Si prefieres retirarte, pulsa en el túnel del extremo derecho o camina hacia la izquierda hasta que la cámara retroceda. Para completar la prueba tendrás que entrar otra vez. Si saltas con Esc antes de la primera acusación, Meathook todavía no recordará la huida.
5. Al salir, selecciona el pollo y el tramo de cable más cercano al poste pequeño. Baja del poste grande y sal por la izquierda para volver al mapa. El escondrijo se muestra una sola vez, independientemente de a quién hayas reclutado primero.

Los textos se editan en los libros de la tienda vudú y Meathook. Las animaciones, sonidos, cámaras y tiempos todavía requieren comparación con la edición DOS.

### Partidas y controles

Guarda en exploración con el personaje parado y sin texto activo. F2 reemplaza el único guardado y F4 lo carga. La web también tiene botones y almacena el estado en la clave isla.coast.save del navegador para ese origen. Windows escribe partida.txt en la carpeta de preferencias de SDL de Isla/Costa. La versión 0.25.0 escribe ISLA 23 y admite partidas 1 a 22. Conserva el progreso de la olla, la porción, el estado de la mezcla y el avistamiento. ISLA 22 añade doce indicadores para el armario de cocina, cereal, premio, identificación, armario del capitán, traslado y apertura del baúl, papel y canela, bandera, cacerola, baúl de bodega y vino. La versión 0.23.0 escribe ISLA 21 y admite las versiones 1 a 20. Conserva cajón, libro, marcapágina, pluma, tinta, baúl y puerta. Guarda al recuperar el control en el camarote o la cubierta. La versión 0.22.0 escribe ISLA 20 y lee las versiones 1 a 19. Añade barcos vistos, temas de financiación, condiciones de negociación, tarjeta, brújula y venta. La versión 0.21.0 escribe ISLA 19 y lee las versiones 1 a 18. Conserva el aviso de Stan, la petición de crédito, la ausencia del tendero, el uso de la campanilla, la carta, la combinación y los giros parciales. Las partidas anteriores generan la combinación al visitar la tienda. La versión 0.20.0 escribe ISLA 18 y lee las versiones 1 a 17. Conserva la visita a la adivina, el pollo, la orilla, la prueba de valor y el reclutamiento. La versión 0.19.0 escribe ISLA 17 y lee las versiones 1 a 16. Añade las cinco jarras, el tiempo restante, el aviso de corrosión, las dos celdas y el trato con Otis. La versión 0.18.0 escribe ISLA 16 y lee las versiones 1 a 15. Los dos campos anteriores a la nota conservan el reclutamiento de Carla y la escena del escondrijo. La versión 0.17.0 escribe ISLA 15 y lee las versiones 1 a 14. Guarda la entrega de la nota antes del campo de la explicación. En guardados anteriores no se registraba la entrega. Con las tres pruebas superadas el encuentro vuelve a activarse en el siguiente acceso al muelle. La versión 0.15.0 escribe ISLA 14 y lee las versiones 1 a 13. El nuevo campo conserva la explicación elegida (0 a 4) o el valor -1 si está pendiente. Las partidas anteriores con el ídolo activan el encuentro al cargar en el vestíbulo o al volver a él. La versión 0.14.0 escribe ISLA 13 y admite las versiones 1 a 12. Los diez campos nuevos conservan la disponibilidad y la compra de la menta, la entrega, el saludo, el nombre, las preguntas por el intercambio y la comida, la entrega del repelente, la lima y el ídolo. La versión 0.13.0 escribe ISLA 12 y lee las versiones 1 a 11. Añade dos indicadores antes de los siete campos del jardín. Uno registra el primer intento de robo y el otro la retirada del jarrón de la partida. El guardado queda bloqueado durante la secuencia. La versión 0.12.0 escribe ISLA 11 y admite las versiones 1 a 10. Añade el sueño de los caniches, la puerta exterior, el jarrón, las dos puertas interiores y el condimento de la carne y el pescado. Haz una copia si quieres conservar el formato anterior. La versión 0.11.0 escribe ISLA 10. Guarda los encuentros con Carla, sus advertencias, los intentos y la secuencia aleatoria del duelo. La camiseta se conserva junto con el estado de la prueba de esgrima. La versión 0.10.0 escribe ISLA 9 con las frases aprendidas y el historial de duelos. Al cargar una partida ISLA 8 con la clase superada se restauran las dos parejas iniciales. Los paquetes 0.9.0 solo pueden leer hasta ISLA 8. ISLA 8 añade el peaje, el pago de la clase y la formación. ISLA 7 incorporó el estado de la puerta de la tienda, los artículos recogidos, el precio consultado, los pagos y la excavación. También conserva la configuración del barranco, la entrada a la sala dividida, el pétalo, el recuerdo de la raíz y el acceso al bosque. La versión 0.11.0 admite partidas 1 a 9. No abras un guardado ISLA 10 con versiones anteriores. Termina la actuación o la conversación y cierra el pergamino antes de guardar. Conserva el inventario de la cocina, la fase del cocinero, las puertas y la primera salida del bar. Guarda con la gaviota en reposo y fuera de las transiciones. No importa partidas DOS. R reinicia la escena sin borrar el guardado. Espacio pausa y reanuda. M silencia el audio en escritorio. En el navegador usa el botón de audio. El navegador puede requerir un clic antes de reproducir sonido.

## Preparación

Desde la raíz del proyecto, en PowerShell, con Visual Studio 2022 y su componente C++ de escritorio, CMake 3.24 o superior, Ninja y Python 3.12 con Pillow 10.2.0.

Para preparar un entorno local con Python 3.12 disponible como python y con Git instalado, ejecuta `./tools/preparar.ps1 -Web -Pruebas` y luego `./build/venv/Scripts/Activate.ps1`. Las opciones añaden Emscripten y las herramientas de pruebas de navegador, respectivamente.

```powershell
./tools/motor.ps1 windows
./build/isla-windows-x64/Release/isla.exe
ctest --test-dir build/isla-windows-x64 -C Release --output-on-failure
```

Para la web se instaló emsdk 4.0.10 localmente bajo build. Si no está instalado, ejecuta una sola vez lo siguiente.

```powershell
git clone --branch 4.0.10 --depth 1 https://github.com/emscripten-core/emsdk.git build/emsdk
Push-Location build/emsdk
python emsdk.py install 4.0.10
python emsdk.py activate 4.0.10
Pop-Location
```

Para generar y servir la versión web, usa estos comandos. El servidor local del puerto 8138 usa el último ZIP web completo de dist/nativo. Si ya está activo, vuelve a generar el paquete y recarga la página.

```powershell
./tools/motor.ps1 web -Package
python tools/jugar.py
```

En otra consola usa `python tests/web.py`, `python tests/mapa.py`, `python tests/pueblo.py`, `python tests/taberna.py`, `python tests/circo.py`, `python tests/bosque.py`, `python tests/tienda.py`, `python tests/puente.py`, `python tests/camino.py`, `python tests/carla.py`, `python tests/mansion.py`, `python tests/audio_despacho.py`, `python tests/despacho.py`, `python tests/despacho.py --completa`, `python tests/menta.py`, `python tests/carcel.py`, `python tests/carcel.py --completa`, `python tests/gobernadora.py` y `python tests/audio_web.py` con Playwright para Python y Chromium instalados. Las pruebas web utilizan el servidor local del puerto 8138. La web y el programa nativo comparten las mismas fuentes. SDL 3.2.20 se compila como biblioteca estática. CMake comprueba el SHA-256 del archivo, que se descarga si no existe la copia en build. Pillow se usa al compilar para leer PNG indexados. Los scripts de investigación y sus dependencias son independientes de la compilación.

## Paquetes y reproducción desde fuentes

Usa `./tools/motor.ps1 windows -Package` o `./tools/motor.ps1 web -Package` para escribir el ZIP en dist/nativo. La prueba `python tests/aislado.py` crea un directorio temporal con CMakeLists.txt, engine, game, assets, las pruebas C++, el compilador de recursos y el lanzador de CMake. Usa el SDK instalado y la biblioteca SDL de la caché o de su URL de descarga. Genera los paquetes y conserva los registros en build/verificacion.

En Linux x64 y macOS se ha preparado `bash tools/nativo.sh`. Ejecuta en la plataforma de destino con Python y Pillow, CMake y un compilador C++20. En Linux se necesitan las bibliotecas de desarrollo de vídeo y audio de SDL. En Mac puede indicarse arm64 o x86_64 como argumento. La ejecución de CTest requiere poder ejecutar esa arquitectura. Las compilaciones de macOS aún no se han probado.

En Ubuntu 24.04 x64 también se puede ejecutar `python3 tools/linux-local.py`. Se necesitan CMake 3.24 o superior, Ninja, Python 3, APT con los índices de Ubuntu, dpkg-deb y las herramientas básicas del sistema. El script consulta los paquetes que faltan para GCC, Pillow, X11 y ALSA. Comprueba los archivos con las huellas SHA del índice local, los extrae en `~/.cache/isla/ubuntu-24.04` y crea una copia temporal del proyecto sin datos DOS. Si un paquete actualizado ya no está en el espejo, intenta usar la revisión base de Ubuntu 24.04 del índice. No instala paquetes globales. La caché depende de la distribución y de las bibliotecas presentes en el equipo.

El paquete se genera en `dist/nativo/x86_64`. Para probar el archivo comprimido ejecuta `python3 tests/paquete-linux.py` con Xvfb, xauth y readelf. Usa un directorio temporal, exige ELF x86-64, comprueba que no hay rutas de búsqueda incrustadas ni dependencia de SDL compartida y ejecuta el primer fotograma por X11. La prueba omite el audio. Para jugar, extrae el archivo y ejecuta `./isla` desde la carpeta extraída. El equipo de destino necesita las bibliotecas de ejecución correspondientes, como X11 y ALSA para el sonido.

Tras generar los paquetes normales y aislados, ejecuta `python tests/comparar.py` para comparar el contenido de cada archivo por SHA-256. Para validar las exportaciones MIDI frente a las partituras JSON, ejecuta `python tests/partituras.py`.

## Editar

Cambia los textos en game/dialogues/mirador.json manteniendo los doce turnos, o actualiza el guion en game/rooms/mirador.hpp si cambias la estructura. Las opciones y respuestas del vigía están en game/dialogues/vigia.json y las condiciones en vigia.hpp. Los puntos de aproximación y zonas se encuentran en game/rooms/0038.json y 0033.json. Las interacciones y transiciones están en game/rooms/costa.hpp. Los PNG se editan conservando los índices. Tras editar, recompila el destino deseado. Los datos se incluyen en el binario. No hace falta copiar las carpetas de fuentes ni datos para ejecutar la aplicación.

El mapa y las salas nuevas usan las fichas 0085, 0048 y 0052. Los archivos JSON de assets/music contienen notas ordenadas por inicio, en pulsos, y parámetros de síntesis. Los MIDI son exportaciones de consulta y no se leen al compilar. El compilador de recursos incorpora las pistas 0100, 0101, 0104, 0108 y 0112.

Las fichas 0028, 0035 y 0041 corresponden al bar, la calle y la cocina. Las animaciones ambientales y los pasadizos están en game/rooms/pueblo.hpp. El recorrido del cocinero, las pertenencias y la gaviota están en game/rooms/cocina.hpp. Las acciones y transiciones se coordinan en game/rooms/costa.hpp. Para editar la secuencia del barco, modifica game/dialogues/barco.json y game/cinematics/barco.hpp conjuntamente. Las acciones de la secuencia dependen del orden de sus 17 intervenciones.

Para editar las frases del bar, cambia las páginas de game/dialogues/taberna.json. Cada clave identifica una intervención o una opción. game/dialogues/taberna.hpp contiene las condiciones y respuestas. game/dialogues/mesas.hpp decide qué opciones mostrar y dibuja los primeros planos de las fichas 0079, 0081 y 0082. Si añades una clave nueva, referencia su nombre en el C++ y recompila. El importador de investigación sobrescribe el JSON y no es necesario al compilar.

La página se sirve únicamente en localhost. Los contenidos artísticos proceden de la copia local. Conserva el proyecto y las compilaciones en privado.

### Reproducibilidad en Windows

Con Visual Studio 2022 y MSVC 19.44, la optimización del archivo SDL_rawinputjoystick.c de SDL 3.2.20 produjo dos instrucciones con distinta anchura de registro en compilaciones independientes. Se detectó al comparar los SHA-256 de isla.exe. Para este archivo CMake desactiva la optimización y el encabezado precompilado. El encabezado precompilado imponía las opciones del resto de SDL y producía el aviso C4653. El cambio conserva el controlador Raw Input. Las demás unidades mantienen las opciones normales de Release.

Usa `python tests/aislado.py windows` tras generar el paquete normal y `python tests/comparar.py Windows` para comparar el contenido extraído. La prueba incluye el ejecutable y la licencia. Las fechas y la compresión del ZIP no intervienen en el resultado.

### Prueba de la fruta caída (0.48.0)

Pulsa F8, selecciona Isla y pulsa 3. Abre Objetos con I, pulsa 6 y vuelve con F8. Esta opción de la playa hace caer la fruta sin añadirla al inventario. Usa Coger sobre los plátanos. La partida guarda la caída y la recogida por separado. F9 devuelve la partida anterior. El desencadenante automático de la aventura está pendiente.

### Regreso con Herman (0.49.0)

En F8 selecciona Raíz y pulsa 6. Pulsa I, 6 y F8 para elegir el regreso con Herman. Tras hablar con Bob, llama a Herman o espera a que Guybrush lo haga. Pídele que te lleve a Mêlée. La elección se guarda y cambia la escena posterior a la caída de Stan. Si saltas directamente a Boda o Final, usa I, 2 y F8 después del salto para marcar la misma variante. F9 vuelve a la partida anterior. La pérdida del barco todavía no se activa de forma natural.

### Callejón de Mêlée (0.50.0)

Antes de volver para la boda, atraviesa el arco desde la calle del vendedor. En la calle principal entra en el callejón situado a la izquierda de la tienda. La primera visita activa al sheriff si aún no le conoces. Pulsa una respuesta, usa 1 a 3 o haz clic en la línea. Esc permite adelantar la presentación y la despedida. Tras la conversación, mira el póster del circo y el cartel de la puerta. Sal por el borde izquierdo. La bandera ALLEY conserva el encuentro hasta que el estado de la mansión ya permite deducirlo.

La prueba tests/callejon.py usa una posición de partida en la calle principal para comprobar ambas visitas. tests/pueblo.cpp recorre el camino desde el mirador y comprueba los carteles y las tres ramas.

### Primera visita a la iglesia (0.51.0)

Desde la calle principal de Mêlée, abre la puerta de la iglesia a la izquierda del callejón. Haz clic con el botón izquierdo para entrar. En la primera parte puedes caminar hasta el altar y guardar dentro. Pulsa en un borde lateral para salir. El botón derecho abre o cierra la puerta. La visita de la boda conserva su propia secuencia. La prueba tests/iglesia.py verifica la música, el guardado y ambas salidas.

### Examinar objetos del laberinto (0.59.0)

En **F8 → Lava → 4** pulsa el paso a la derecha a media altura de la plataforma superior (316, 53). Tras cruzar, usa **Mirar** en el corazón (96, 28). Vuelve a mirarlo y después prueba con las cabezas (164, 124). También sirve el botón derecho. El texto se repite hasta cambiar de objeto. Las setas tienen sus propias respuestas.

La partida admite el campo opcional `DETAILS` después de `MAZE`. Guarda el avance de las reacciones y el último objeto examinado de la serie. Las partidas anteriores empiezan sin reacciones. La entrada a una nueva sala 39 olvida el último objeto, pero conserva el avance. El cambio de mitad mantiene ambos datos.

### Colores de las cuevas (0.58.0)

En **F8 → Lava → 3**, pulsa la cueva del extremo derecho. Los verbos y objetos se muestran en rojo en el pasillo y el laberinto. Al subir a la explanada se restablecen los colores habituales. Los ciclos de paleta se definen en `game/cinematics/luces_cueva.hpp`. Los fondos VGA extraídos no utilizan los seis índices animados.

### Editar el laberinto (0.57.0)

[Salas](http://127.0.0.1:8139/salas) permite componer el laberinto, añadir o retirar imágenes, desplazarlas y seleccionar las zonas transitables de cada pieza. Consulta la [guía del editor](../editor/README.md#laberinto). El servidor comprueba las revisiones de ambos JSON. Para una puerta se admite un ajuste de hasta ocho píxeles desde su destino al camino más próximo de cada combinación compatible.

Para contrastar la vista previa con el motor desde la raíz en Linux, ejecuta estas órdenes con Python, Playwright, Chromium y un compilador C++20 instalados.

```sh
python3 tests/editor_laberinto.py --cxx
g++ -std=c++20 -I. -Ibuild/prueba-laberinto tests/mapas_laberinto.cpp -o build/mapas
build/mapas > build/mapas.txt && cmp build/prueba-laberinto/expected.txt build/mapas.txt
```

La prueba modifica la puerta 509 en una copia, duplica las piezas 1 y 11 y pasa las dos variantes al grupo 1. Compara los indicadores de cada zona y la tabla completa de primeros pasos de las 40 combinaciones resultantes.

Desde 0.61.21 el motor sortea las piezas por lado y grupo en el orden de `game/rooms/laberinto.json`. La posición en la lista, numerada desde 1, sigue siendo el identificador de guardado. Las primeras diez piezas se interpretan como oeste y las ocho siguientes como este. Las nuevas se añaden al final con el campo booleano `east`. No reordenes la lista si quieres conservar las partidas. La prueba nativa de variantes comprueba la selección aleatoria, la carga de las piezas nuevas y el rechazo de una pareja con los lados intercambiados.

### Editar el movimiento (0.56.0)

En [Salas](http://127.0.0.1:8139/salas) pulsa **Caminos**. Los puntos amarillos se pueden arrastrar. **Probar ruta** muestra cómo el algoritmo base ajusta dos clics al mapa. La [guía del editor](../editor/README.md) explica cómo guardar y qué estados de la historia quedan fuera de la vista previa.

El servidor usa editor/caminos.py para traducir al editor las operaciones nearest y route de engine/navigation/path.hpp. Desde 0.61.12 puedes crear zonas en 31 salas y usar **Conexiones** para editar pasos bidireccionales cuando haya dos zonas o más. El editor añade cada zona al final del mapa, manteniendo los índices de los guiones. Hereda la profundidad y la escala de la zona seleccionada y empieza activa, sin conexiones. Al modificar un paso se recalculan los primeros saltos por búsqueda en anchura desde cada destino. En los empates se mantiene la elección anterior si sigue siendo óptima. Las filas equivalentes conservan los intervalos originales. Mover solo vértices conserva la tabla de rutas. La escala, profundidad y los indicadores de bloqueo se mantienen. tools/recursos.py incorpora los vértices al mapa C++ de cada escena. El juego sigue funcionando sin Python durante la partida.

Pruebas con Python, Playwright, Chromium y un compilador C++20. Ejecuta desde la raíz en Linux. La primera prueba crea una copia temporal del mirador, arrastra un vértice compartido y comprueba el rechazo de cambios inválidos, la recarga, el respaldo y la detección de escrituras simultáneas. La segunda compara el movimiento del motor con el camino esperado en esa copia. La última contrasta 60 pares de puntos por mapa base y por variante con conexiones modificadas o zonas nuevas, con una semilla fija.

    python3 tests/editor_caminos.py --cxx
    c++ -std=c++20 -I. -Ibuild/prueba-caminos tests/ruta_editor.cpp -o /tmp/ruta-editor
    /tmp/ruta-editor
    python3 tests/contrastar_caminos.py

## Prueba de salas con F7

El editor guarda cada sala nueva en un JSON numerado de 1000 a 9999. El campo `background` identifica la plantilla. El campo opcional `customBackground` identifica por SHA-256 el PNG de `assets/backgrounds/custom/`. El editor y el compilador validan el archivo. El generador guarda tres bytes RGB por píxel en el mismo bloque comprimido que las imágenes indexadas. F7 omite las máscaras de la plantilla mientras usa este fondo. Consulta [cómo importar una imagen](../editor/README.md#usar-tu-propio-fondo). Las zonas de interacción y los caminos se copian al crear la sala. El generador de recursos incluye las salas nuevas en la compilación siguiente.

El editor asigna al objeto nuevo el siguiente número tras el mayor identificador actual de la sala. Conserva la entrada en primer lugar e inserta el objeto justo después. El visor omite la entrada al buscar la primera zona pulsada. Al eliminar una zona se elimina su enlace en la misma escritura del JSON. El servidor comprueba la revisión de la sala para evitar sobrescribir cambios de otra ventana.

En una sala creada por el editor, cada elemento de `transitions` asocia el identificador de un objeto con una sala de destino, por ejemplo `{"object":494,"destination":"1001"}`. El generador comprueba que la salida sea única para ese objeto y resuelve el destino al índice de la sala compilada. El objeto 0 se reserva para la entrada. Los enlaces son unidireccionales. Solo se activan al alcanzar el punto transitable más cercano al destino del objeto o al interactuar a distancia si el objeto lo permite.

El visor de `game/prueba_salas.hpp` usa su propia pantalla y su propio personaje. Mientras está abierto, la partida queda en pausa y se bloquean el guardado y la carga. La interfaz web consulta el número de salas compiladas para mostrar el botón de prueba. Consulta los [pasos de creación](../editor/README.md#crear-y-probar-una-sala).

## Inventario de la bodega

La cuerda ocupa la quinta fila de la última página del inventario del barco. En `Supplies::encode` la cadena de doce indicadores del barco admite un sufijo opcional `1` para la cuerda recogida. Al cargar una partida anterior el campo ausente deja la cuerda en la bodega. El editor de diálogos permite cambiar su nombre y su descripción en **camarote**. Conserva el marcador `{objeto}` para insertar el nombre.

## Cocina del barco y reducción de destellos

Desde la versión 0.61.17, la olla y el fuego se animan juntos aunque el personaje cambie de dirección o empiece a caminar. Para observarlos, abre F8 y elige **Cocina del barco**. Para probar la secuencia del vapor, elige **Receta con ingredientes** y completa la receta.

**Al completar la receta, la escena cambia rápidamente de color durante cuatro pasos del motor.** En Windows puedes omitir esos destellos al iniciar el juego desde la carpeta del ejecutable con `.\isla.exe --reduce-flashes`. En Linux y macOS pasa el mismo argumento al ejecutable. En la web, activa la preferencia de movimiento reducido del sistema antes de abrir la página. Si la cambias con la partida abierta, guarda y recarga la página para que el juego vuelva a leerla.

La opción conserva el vapor, los diálogos y el ritmo de la secuencia. Solo afecta a los cambios de paleta de la receta. Los [guiones de la cocina](../research/cocina-barco.md) detallan los colores, los tiempos y las comprobaciones.

## Conversación en cubierta y cartel fantasma

En la cubierta del barco, pulsa con el botón derecho sobre la tripulación para hablar. Elige una frase con el ratón, mediante un toque o pulsando su número. El tema del mapa requiere tener el papel del camarote. Al avistar la isla cambia la conversación. Los [temas y las respuestas](../research/motin.md) se editan en `game/dialogues/camarote.json`.

La partida conserva los temas mediante un sufijo opcional de siete bits tras el inventario del barco. Los guardados anteriores se leen con los temas sin visitar. No se guarda mientras haya opciones o páginas en pantalla.

En la cubierta del barco fantasma, camina hacia la derecha y examina el cartel junto a la puerta. La zona de la sala 77 empieza en (456,80). El personaje se acerca a (441,118) y muestra las dos páginas de `ghostSign` en `game/dialogues/playa.json`. En el editor de salas puedes ajustar la posición y el punto de llegada del objeto 995.

## Herman en el fuerte

En **F8 → Rutas → 1**, pulsa **I** y añade **6 · Catalejo** y **7 · Visita de Herman**. Cierra con **F8**. Para probar la lente, abre el catalejo antes de activar la visita. Herman espera mientras Guybrush esté entre las coordenadas horizontales 171 y 199. Camina hacia un extremo para que entre. Sal al mapa y vuelve para oír el segundo saludo.

La opción 7 simula el bit 137 en la partida temporal. El campo opcional `FORTVISIT` conserva la condición, si ya hubo presentación y si terminó la visita de esta entrada. El registro `VISITOR` guarda las preguntas compartidas aunque todavía no hayas visitado la cumbre ni la charca.

## Catalejo del fuerte

En el fuerte, pulsa con el botón derecho sobre el catalejo para leer el aviso. Usa **Coger** y se abrirá la página de inventario del objeto. Al usar **Abrir**, el catalejo se convierte en una lente. Si lo abres antes de recogerlo, recoge después la lente en el mismo sitio.

Para observar el paisaje, conserva el catalejo intacto y elige **Mirar** o **Usar** sobre su nombre en la terraza o la cumbre. También puedes iniciar cualquiera de esos destinos desde F8 y añadir el catalejo con **I**. Pulsa para avanzar las páginas o usa Esc para abandonar la observación.

En una sesión de prueba de la terraza o la cumbre, pulsa **I**, **6** para añadir el catalejo y **7** para marcar **Barco hundido**. Cierra el menú con **F8**. Las tres primeras vistas muestran restos a la derecha, de frente o a la izquierda. Las otras cuatro conservan sus descripciones. La marca también cambia el saludo de Herman en la playa y el regreso. Para deshacer la prueba, vuelve a elegir el destino o pulsa **F9** para recuperar tu partida.

El campo opcional `OPTIC` de la partida conserva el catalejo recogido (1), la lente recogida (2) o la lente en el suelo (3). Sin este campo, el catalejo está en el fuerte. Hay siete ramas de texto en [la escena](../research/catalejo.md). La primera visita empieza en la segunda vista. En la cumbre faltan dos poses del traje 100 y se mantiene el último fotograma de la animación de levantar el catalejo.

### Cambiar de vista

En la terraza, elige **Empujar** y pulsa sobre la mitad izquierda de «arte primitivo» para avanzar una posición. **Tirar** en ese lado retrocede. En la mitad derecha las acciones se invierten. Antes del primer giro, el botón derecho describe la escultura. Después repite el último sentido desde cualquiera de los lados. Al llegar al tope, prueba la acción contraria.

Vuelve a mirar por el catalejo para ver qué ha cambiado. La terraza y la cumbre comparten las siete vistas. El guardado recuerda la posición y el último sentido. Las partidas anteriores al cambio empiezan en la posición 2, sin un giro previo.

## Seguimiento de cámara

En el callejón y el claro del tesoro puedes caminar por la zona central de la pantalla sin que se mueva el fondo. Si Guybrush rebasa esa zona, la cámara avanza en pasos de ocho píxeles hasta alcanzar su franja central o el borde de la sala. El guardado incluye el encuadre y el estado del seguimiento en el bloque opcional `@FOLLOW`. Al cargar una partida anterior sin ese bloque se reconstruye el encuadre a partir de la posición del personaje.

## Pistas de animación

Al cruzar un borde lateral se descartan columnas de origen antes del muestreo. El editor reproduce el recorte del motor en Caminos y Cámara. En un lienzo de 320 píxeles, una primera columna reflejada en X = 320 puede aparecer en X = 0 de la fila siguiente. Se comprueba que la fila de destino siga dentro del lienzo. El plano elegido oculta al personaje y el texto se pinta encima.

El [escalado de trajes](../research/escalado.md) utiliza umbrales por fila y columna. Varias columnas de origen pueden pintar el mismo píxel y una fila puede omitirse entera. La primera columna reflejada se sitúa en la coordenada del actor menos el desplazamiento de la celda. La marca `mirrorFlag` de los trajes 0047 y 0107 conserva la orientación original aunque el actor mire a la izquierda. La prueba nativa `escalado` recorre todas las escalas de 1 a 255 y comprueba el dibujo con y sin máscara.

`Actor::renderActions` resuelve primero las sustituciones y capas ocultas. Después recorre las capas visibles por orden de índice. `Cell::positioned` aplica el desplazamiento acumulado al origen de una copia de la celda. A continuación suma `dx` y resta `dy` para la siguiente capa. Cada dibujo empieza con ambos acumuladores en cero. El reflejo y la escala se aplican después de la suma para evitar redondear cada término por separado. El editor usa la misma secuencia en `poseCells`. La [sonda de la edición DOS](../research/postes.md#desplazamientos-entre-capas) mide las coordenadas antes del escalado.

El [editor de animaciones](../editor/README.md#animaciones) modifica la secuencia de una capa y las posiciones de las imágenes compartidas del traje. El compilador lee las acciones de `assets/animations` y los PNG de `assets/sprites`. La clave de cada acción combina el número de pose multiplicado por cuatro con la orientación (0 izquierda, 1 derecha, 2 frente, 3 espalda). La vista previa se basa en `Actor::renderActions` y compone las capas con su orden numérico. No ejecuta los guiones particulares de cada sala.

### Planos de profundidad de F7

En una sala con fondo propio, `customMasks` contiene dos listas de intervalos de píxeles. El índice es `y * width + x`, contado desde cero. El inicio se incluye y el final se excluye. Los intervalos se ordenan, se fusionan cuando se tocan y pueden pasar de una fila a otra. Por ejemplo, `[[[0, 10]], []]` cubre los diez primeros píxeles en el primer plano y deja vacío el segundo.

`customDepth` en cada zona transitable selecciona 0 para pasar por delante, 1 para aplicar el primer plano o 2 para aplicar el segundo. La profundidad de la plantilla queda intacta. El editor guarda ambos planos y las profundidades de forma conjunta tras comprobar la revisión. El generador valida los intervalos y crea dos mapas de bytes enlazados dentro del mismo bloque comprimido que el fondo.

La previsualización consulta la zona a cada paso de 4 × 1 píxeles como máximo, igual que el protagonista de F7. El recorte del personaje se aplica antes de componerlo sobre las guías. El escalado del lienzo del navegador puede diferir en los bordes del sprite respecto al rasterizado del motor. Consulta las [instrucciones de dibujo](../editor/README.md#dibujar-máscaras-de-profundidad).

### Verificar los fondos personalizados

En una consola de desarrollo de Visual Studio, desde la raíz, ejecuta

```powershell
python -B tests/editor_fondo.py --cxx
python -B tests/compresion.py --header build/prueba-fondo/recursos.hpp
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /I. /Ibuild/prueba-fondo tests/prueba_fondo.cpp /Fobuild/prueba-fondo/prueba.obj /Febuild/prueba-fondo/prueba.exe
./build/prueba-fondo/prueba.exe
```

La primera prueba usa Chromium y una copia temporal del proyecto. Genera tres salas que no se incorporan a tu partida. La sala Reparto contiene un personaje totalmente cubierto y otro parcialmente visible. La prueba C++ comprueba el dibujo del visor F7, los 46.080 píxeles RGB sin el personaje encima, el recorte de cámara, el paso entre dos planos, la recuperación de la plantilla con sus máscaras y el regreso al fondo personalizado.

### Actores del visor F7

Cada actor puede incluir un campo opcional `dialogue`. El editor y el compilador comparten la validación. El nombre admite 30 caracteres, el saludo y cada respuesta 240 y las preguntas 42. La lista admite entre cero y tres preguntas.

```json
{"name":"Lina","greeting":"¡Hola, viajero!","choices":[{"question":"¿Dónde estamos?","answer":"En la isla."}]}
```

En salas con fondo y máscaras personalizados, cada registro de `actors` admite el entero opcional `depth` entre 0 y 2. Cero o la ausencia del campo deja el personaje delante del decorado. Los valores 1 y 2 eligen el plano que recorta el traje, incluida la animación al recibir objetos. La máscara solo recorta al personaje que se está dibujando, sin borrar los anteriores.

Al pulsar en esas salas, el visor comprueba primero los píxeles del protagonista y luego los de los personajes colocados en orden inverso al dibujo. Una figura visible sin diálogo bloquea el acceso a los interlocutores que cubre. Las zonas transparentes y enmascaradas permiten seleccionar lo que se vea detrás. En las demás salas se mantiene la detección del dibujo del personaje con un margen junto a sus pies.

Al seleccionar un interlocutor, el protagonista busca un punto transitable cercano y abre el diálogo tras alcanzarlo. Las preguntas largas pueden aparecer abreviadas en el menú y se muestran completas al elegirlas. Al cambiar de sala o salir de F7 se descarta la conversación. Las respuestas todavía son fijas.

La lista opcional `actors` de una sala personalizada contiene registros como `{"costume":"0075","action":"161","x":160,"y":120}`. El ejemplo requiere crear antes la acción 161 en ese traje. El compilador comprueba que la acción contiene imágenes, valida los límites del fondo y genera una referencia al traje por cada personaje. F7 reinicia el contador de animación al entrar en la sala y cambia de fotograma cada cinco pasos. Las poses 1 a 3 permiten ver la base, la marcha o el reposo. Las demás se superponen al reposo.

### Reglas con varias condiciones

En una regla de F7, `required` y `expected` definen la primera comprobación. Para combinarla con otras se añaden juntos `mode` y `extra`. Por ejemplo, este objeto solo se abre si ya se obtuvo la llave y la pista y el sello está inactivo.

```json
{
  "required": "llave", "expected": true,
  "mode": "all",
  "extra": [
    {"required": "pista", "expected": true},
    {"required": "sellado", "expected": false}
  ],
  "change": "abierta", "value": true,
  "blocked": "Falta un requisito", "success": "Cofre abierto"
}
```

El modo `all` exige todas las comprobaciones y `any` acepta una o más, incluida la primera. Ningún nombre puede repetirse entre las condiciones. Para una sola comprobación se omiten ambos campos adicionales. En una pregunta se omiten también `blocked` y `success`. La regla controla su visibilidad y el cambio se aplica al empezar la respuesta.

El servidor y el generador usan `validate_rule` en `tools/ramas.py`. El generador guarda el modo en `Rule::any` y hasta siete comprobaciones adicionales en `Rule::extra`. El visor F7 evalúa ambas clases de reglas con `Preview::matches`. La prueba del cofre comprueba las ocho combinaciones, y la de la pregunta comprueba las cuatro combinaciones de dos estados.

Para contrastar los píxeles de la animación con el visor, genera los recursos de prueba en una copia temporal y compila el recorrido con C++20.

```sh
python3 tests/condiciones.py
python3 tests/editor_salas.py
python3 tests/editor_actores.py
python3 tests/animaciones.py --cxx
g++ -std=c++20 -I. -Ibuild/prueba-actores tests/actores.cpp -o build/prueba-actores/actores
build/prueba-actores/actores
```

## Folletos de Stan

La tabla `departure::leaflets` de `game/cinematics/zarpar.hpp` enlaza los identificadores, las etiquetas y las claves de `game/dialogues/zarpar.json`. En el camarote ocupan las primeras tres filas de la primera página. En la isla están en la segunda página. Con «Dar» seleccionado, el botón izquierdo sobre el segundo folleto prepara la entrega en el poblado. El botón derecho permite leer y cancelar la selección. Los otros dos folletos siguen disponibles después del intercambio.

## La prueba del circo

El diálogo de la carpa admite dar la cacerola a cualquiera de los hermanos o usarla directamente en el inventario. El nombre bajo el cursor y la entrega comparten las [franjas del traje](../research/circo.md#selección-de-los-hermanos). Al editar las capas del traje 27 también cambia la zona de selección. En `game/rooms/circo.hpp` la fase `Approval` espera al fin de la frase antes de pasar a `RemovePan`. Los textos están en `game/dialogues/circo.json`. Las pistas 26 y 30 de `assets/animations/0040.json` muestran las dos direcciones del gesto. Se presentan cinco imágenes por pista. La cadencia exacta de DOS queda pendiente de comparación.

## Curva del camino del circo

En la sala 52 el cambio de zona se evalúa tras cada paso, antes de ejecutar la orden pendiente. Entrar en la zona 6 con X mayor de 200 cancela la ruta y la orden. Una nueva orden desde esa zona permite continuar.

Las partidas de versión 23 pueden incluir `@CLEARING posición destino` antes de los datos de seguimiento del tendero. Se guarda durante el movimiento de cámara y justo en X 228, donde son válidos ambos destinos. La posición debe estar entre 0 y 176 y el destino debe ser el extremo correspondiente a la posición del personaje. Al cargar partidas anteriores sin la marca se conserva la regla anterior, con la cámara a la izquierda en X 228.

## Luces del bosque

Los claros 201 a 220 usan el traje 114. La imagen se edita en `assets/sprites/0114.png`. El centro usa la entrada 12 y el contorno la 4. El código de `game/rooms/luciernagas.hpp` cambia los colores solo al dibujar cada luz. La semilla depende del claro, por lo que entrar de nuevo o cargar la partida reinicia la animación sin consumir números aleatorios de las conversaciones.

## Excavación del tesoro

`game/cinematics/tesoro.hpp` controla las pausas, la cámara, los dos trajes y los sonidos. La animación continúa durante las panorámicas. Los sonidos editables están en `assets/sounds/0059.json` y `assets/sounds/0060.json`. Escape interrumpe el primer efecto y conduce al mismo cierre que el recorrido normal. El cierre ignora nuevos saltos. La camiseta y la prueba del tesoro se registran al terminar la acción 7. Las partidas se vuelven a habilitar en ese momento.

## Entregas en la tienda

Usa «Dar», elige un artículo y pulsa sobre el tendero. Los diálogos se editan en `game/dialogues/tienda.json`. La pala pagada usa `returnShovel`. La nota alterna `fool` y `retort`. Las respuestas de espera se muestran al cabo de 15 segundos, con intervalos posteriores de 10 a 20 segundos. Los mensajes de espera son independientes del menú de compra. El marcador opcional `@CAUGHT` de la partida conserva el intento de salir sin pagar mientras el encargado estaba fuera.

## Regreso del tendero

El intento de salir sin pagar abre una secuencia en `Shop::collect`. El estado `Collect` impide abrir el menú antes de que los dos actores alcancen el mostrador. La partida conserva `@CAUGHT` si el tendero ya ha sorprendido a Guybrush. El sufijo opcional de esa marca, como en `@CAUGHT:2`, cuenta las interrupciones del recorrido hacia la casa de Carla. El contador se limita a siete porque todos los valores superiores usan la misma respuesta. Las partidas anteriores sin sufijo se leen con contador cero.

## Presencia del tendero y campanilla

`Shop::arrive` decide si el tendero está presente. Si se está siguiendo al tendero hacia casa de Carla, la tienda queda vacía. En los demás casos, una de las cuatro posibilidades lo deja fuera. La partida conserva el estado del generador en `@SHOP` y la visita pendiente a Carla en `@ERRAND`. Al cargar se respeta la presencia guardada.

Desde 0.61.78 el sufijo opcional `@BROWSE` de ISLA 23 precede a `@SHOP`. Almacena la semilla de los comentarios, la espera del próximo comentario, la espera del saludo, el identificador de la intervención, las páginas restantes y la duración restante de la página visible en pasos del juego. Los identificadores 1 a 13 corresponden a los comentarios de LS 212 y 14 a 17 a los saludos de LS 200. El cero indica que nadie está hablando. Al cargar se reconstruyen las frases desde los diálogos editables sin repetir el recado. Fuera de la tienda solo se conserva la semilla y el resto vuelve a valores iniciales. Las partidas anteriores sin este sufijo comienzan con 450 pasos de espera. Las versiones anteriores del motor no leen el sufijo nuevo.

Al tocar la campanilla, el tendero aparece tras 30 pasos y habla 15 pasos después. Las frases `neverFails`, `youAgain` y `masterSays` están en `game/dialogues/tienda.json`. Escape permite ir al menú de compra una vez que empieza a hablar.

### Usar puertas

Pulsa **U** y haz clic en la puerta sin seleccionar un objeto del inventario. Guybrush comprueba el estado al llegar y ejecuta Abrir o Cerrar. Para atravesar una puerta abierta usa **W** y haz clic. El cocinero aún puede impedir el acceso. En el gimnasio se llama al instructor.

Tras entregar el ídolo, el clic derecho en la puerta de la choza propone Abrir o Cerrar desde ambos lados. Desde fuera también puedes usar **Empujar** o **Tirar**. ISLA 23 añade la marca opcional `CLOSED` tras los dos valores de `GIFT` cuando esta puerta está cerrada. Los guardados antiguos de la aldea aceptada se cargan con la puerta abierta. Una versión anterior del motor no reconoce la marca.

### Guybrush · Acciones imposibles

Selecciona este libro en el editor para cambiar las siete respuestas de `game/dialogues/respuestas.json`. La vista previa sitúa `parrot` en la casa de Meathook y `reach` en la playa. Las demás respuestas se muestran sobre la calle alta y se comparten entre varias salas. Guarda y recompila para verlas en el juego.

### Orden sobre los verbos

Pulsa **G** y selecciona la pala en la tienda. La fila superior muestra «Dar pala a». Al mover el cursor sobre el tendero aparece «Dar pala a tendero». Pulsa **L** para cancelar la selección y mirar otro objeto. Al pasar por la pala verás «Mirar pala».

En la costa y a bordo, **Usar** consulta `game/objects/preposiciones.json`. La clave es el número del objeto. Los valores 129 y 131 corresponden a «en», 130 a «con» y 132 a «a». Si no hay clave se omite la preposición. La cocina del barco tiene excepciones en `Coast::commandTitle`. Al cambiar este archivo vuelve a compilar.

En Isla Mono, pulsa **U** y selecciona la pluma fantasma. La orden «Usar pluma fantasma con» se completa al apuntar a la tripulación dormida. Pulsa **L** para pasar a Mirar y cancelar la selección. Las dos cuerdas comparten nombre y la fila resaltada indica cuál has elegido.

En el camarote del barco fantasma puedes elegir primero la llave de la pared o la brújula del inventario. Si eliges la llave, puedes pasar las páginas de la bolsa hasta encontrar la brújula. Las demás selecciones de inventario se cancelan al cambiar de página.

### Sugerencias del cursor

En la tienda, apunta a la pala para resaltar **Mirar** y al tendero para resaltar **Hablar a**. El amarillo indica la sugerencia. La orden que estás preparando sigue escrita encima de los verbos. Selecciona **Hablar a** y apunta a la pala para comprobar que la fila deja el destino vacío.

Las sugerencias fijas se editan en `game/objects/sugerencias.json` y los destinos iniciales de Hablar a y Dar en `game/objects/destinos.json`. Para las sugerencias que dependen del estado de una puerta o de otro puzle, consulta `Coast::suggestedVerb`. Vuelve a compilar después de editar.

## La presa del río

En el fuerte, empuja el cañón o tira de él. Recoge la pólvora del suelo y el catalejo. La bala también se puede recoger. Abre el catalejo en el inventario para conseguir la lente. Ve a la bifurcación del río, usa el puñado de pólvora con la presa y, sin alejarte, usa la lente con el sol. Tras la explosión, el mapa muestra el río y en la charca ya puedes alcanzar la cuerda.

Las dos zonas de la presa comparten una carga. La pólvora sobrante se queda en el fuerte y se puede recoger otro puñado tras gastar el anterior. El guardado conserva la bala, el puñado y la carga mediante el bloque opcional `POWDER`. El estado del cañón sigue vinculado a la aparición de Herman en `FORTVISIT`.

La sala 80 controla el vuelco y la recogida en `game/rooms/archipielago.hpp`. En la sala 15, `game/puzzles/charca.hpp` separa el enfoque de la lente, la explosión y el avance del agua hasta el mapa central. La secuencia adapta LS 200 y SC 44. El plano general emplea 16 cuadros sin Guybrush, 15 con él y 5 de cierre. Quedan por contrastar con DOS el ritmo de la onda, el sonido y la distancia de encendido.

### Encendido con piedra de mechero

Recoge la roca que sujeta la nota en la bifurcación. Si quieres identificarla, elige Mirar en la segunda página de equipo. Una vez cargada la presa, elige Usar con la roca y selecciona la bala de cañón, la brújula magnética o el catalejo cerrado. El inventario conserva la selección al pasar de página. También puedes empezar con la bala o, en el cauce, con la brújula. La lente separada sirve para enfocar el sol.

La rutina del objeto 163 admite el golpe antes de identificar la piedra. La identificación habilita la pista sobre el metal. La comprobación de proximidad es la misma que al usar la lente. Si Guybrush está lejos, la carga permanece en la presa. El cañón del fuerte también permite hacer el gesto, sin encender la carga de otra sala.

### Quitagrapas y cacerola

El saqueo de la mansión entrega el quitagrapas (892). Al zarpar se encuentra junto a la camiseta, salvo si Guybrush aún tiene un pétalo. En ese caso dispone de una página adicional. En Isla Mono está en la página de las herramientas. Selecciona la roca con Usar y después el quitagrapas para intentar encender la presa.

La cacerola admite la orden en ambos sentidos para los ingredientes de la receta. Con el quitagrapas importa el orden. Usarlo directamente provoca un comentario. Seleccionar primero la cacerola y después la herramienta la descarta si se ha obtenido la receta y aún faltan ingredientes. El bit 2048 del estado de la sopa guarda el descarte por separado de los ocho ingredientes. Las partidas anteriores conservan la herramienta si ya se había saqueado la mansión.

## La roca de la cima

En la terraza, empuja la parte izquierda de la escultura o tira de la derecha para aumentar el ángulo. Usa el catalejo para comprobar hacia dónde apunta. Sube a la cima y empuja la roca. Para repetir el lanzamiento, elige Coger en el montón de rocas. Guybrush lleva una hasta el saliente y la coloca.

La posición inicial 2 apunta al barco. Al hundirlo cambia la vista del catalejo y se activa el regreso con Herman. Otro disparo al mismo punto produce un chapuzón. En la posición 4 el golpe sacude el platanero y hace caer dos plátanos. Hay que volver a la playa para recogerlos. Los siguientes impactos no producen más fruta.

El archivo `game/cinematics/lanzamiento.hpp` contiene la trayectoria y los tiempos de las dos fases de vuelo. El guardado opcional `SHOT` conserva si se ha empujado la roca, si se ha colocado una de repuesto y qué variante está visible. Los estados de la fruta y el barco se conservan en `FRUIT` y `HERMAN`.

## Saludo y presentación del barco

En la sala 83 el texto se ajusta al ancho disponible alrededor del hablante al presentar la frase. El reloj cuenta los glifos después de sustituir los espacios de separación por saltos de línea. La posición horizontal se conserva durante el mensaje, incluso si el personaje se desplaza. Cada página vuelve a leer la preferencia de velocidad al comenzar.

El saludo comienza un ciclo después de que Guybrush se acerque a menos de 100 píxeles de Stan. Las frases de la presentación en la voz 255 se dibujan en el centro superior, con tinta 13. Los clics avanzan las frases y respetan las pausas de la salpicadura. Esc sigue permitiendo saltar hasta Otis. [La prueba de referencia](../research/reloj_embarque.py) necesita la copia de DOS y la compilación de pruebas de Windows.

## Llegada de la tripulación

En la sala 83, Carla empieza a andar durante la última respuesta de Otis. Guybrush pregunta por el dinero sin esperar a que llegue. La respuesta de Carla requiere que haya terminado el recorrido y la frase de Guybrush. Meathook entra tres pasos después de empezar el comentario de Carla sobre el barco. Su primera frase espera tanto a Carla como al final del desplazamiento.

La prueba de pueblo recorre las cuatro respuestas a Otis combinadas con las cuatro respuestas a Carla. [El contraste del guion](../research/zarpar.py) comprueba las esperas y los giros en LS 200. Si se elige la cuarta respuesta a Carla, Esc y el botón secundario dejan terminar el encuentro con Meathook. El clic normal sigue avanzando las frases. En las otras tres ramas se puede saltar al título.

[La prueba de las elecciones](../research/elecciones_embarque.py) ejecuta las instrucciones de la sala 83 con el intérprete de referencia. Los bucles 076A y 09FB sortean un valor entre 0 y 1, ceden un ciclo y comprueban la variable 193. Los valores 120 a 123 seleccionan las respuestas. El resultado aleatorio se descarta. El motor avanza los dos registros al mostrar cada menú y cada tres pasos hasta entregar la respuesta. La bodega hereda esos registros al zarpar. La escena comienza con las semillas iniciales, por lo que queda pendiente reconstruir el estado acumulado de las salas anteriores.

En 0A5C el intérprete guarda 0A5E en `DS:4CBE`. Esa instrucción salta a 0C23. La réplica de la cuarta opción pasa de 0A56 a 0A82 sin registrar el salto. En 0C23 se borra el destino. Mientras Guybrush dice la opción elegida, el menú permanece oculto y no acepta otra elección. Al terminar la frase, por tiempo o por clic, pasan dos ciclos de guion (seis pasos a 30 Hz) antes de que conteste Otis o Carla. Los clics no acortan esta pausa. El salto de las tres primeras respuestas de Carla queda disponible cuando ella empieza a contestar.

La prueba de referencia ejecuta SC 14 desde 00FE con la ranura 0 y cuatro duraciones simuladas de mensaje activo. Comprueba que se reanuda en 00FE mientras hay voz, que guarda 0101 y 0102 en `DS:6002` tras cada cesión y que solo en 0105 copia la opción de `DS:6242` a la variable 193. La segunda prueba ejecuta juntos ambos fragmentos en el planificador 0649C. Se sustituye la carga de recursos y se añade una cesión al final de cada fragmento para observar los contadores. Con SC 14 en la ranura 1 y LS 200 en la 2, el menú consume la respuesta en el ciclo 2, tomando como ciclo 0 el final del mensaje. Al invertir las ranuras la consume en el ciclo 3. El motor usa el primer orden. Queda medir la asignación efectiva de las ranuras durante una partida completa.

## El casco durante la entrega

En la sala 83, LS 200 entre 03B6 y 040D espera tres ciclos tras la pregunta de Stan, activa la pose 7 del actor 9 y arranca el efecto 15. Nueve ciclos después detiene el 15 antes de iniciar el 16. Ambos usan el mismo grupo y el segundo tiene menor prioridad. Tras otros quince ciclos los personajes se miran y Stan confirma el trato. La orden de detener el 16 llega al terminar ese mensaje.

[Voyage](../game/cinematics/viaje.hpp) cuenta 9, 36 y 81 pasos acumulados a 30 Hz desde que termina la pregunta. Son tiempos nominales derivados del guion. El contador avanza aunque no haya dispositivo de sonido. Al saltar a Otis se cancelan los dos efectos sin borrar sonidos de otros grupos. [La prueba del pueblo](../tests/pueblo.cpp) observa las órdenes en cada paso y [la travesía en Chromium](../tests/travesia.py) comprueba la salida de audio.

## Despedida y entrega del manual

En LS 200, las cuatro frases de 040F a 045D se sustituyen a los 12, 15, 12 y 12 pasos respectivamente. Un clic puede quitar el texto antes de tiempo. El siguiente mensaje mantiene su turno. Stan espera a terminar «Me voy» antes de caminar hacia X 80. Guybrush se vuelve al cabo de siete ciclos. El vendedor regresa a X 120 mientras ofrece el manual y Guybrush extiende la mano durante 18 pasos a 30 Hz cuando han terminado tanto la frase como el recorrido.

Tras el regalo, Stan se acerca a 15 píxeles para su última frase y sale hacia X −25. Al cruzar X 20, Guybrush se vuelve hacia el jugador. Otis comienza su entrada quince pasos después, incluso si sigue en pantalla el comentario sobre la garantía. El saludo espera la llegada de Otis y el fin del comentario. Al saltar con Esc se descartan el recorrido, el gesto, los sonidos del casco y las esperas pendientes.

Las instrucciones están comprobadas en [research/zarpar.py](../research/zarpar.py). En el recorrido normal Otis llega a X 168. El salto lo coloca en X 169 y fuerza la pose 8 del casco. Las respuestas coinciden en ambas rutas.

## Movimiento del embarque

Los cinco personajes usan [Stride](../engine/navigation/stride.hpp). Cada uno conserva los restos de su propio tramo y avanza una vez cada tres pasos a 30 Hz. Las zonas del muelle tienen escala 255. El [análisis de DOS](../research/pasos.md) explica por qué avanzar hacia la derecha y hacia la izquierda puede llevar distinto número de ciclos. [WalkCycle](../engine/animation/walk.hpp) consume los puntos de paso que calcula la ruta de cada actor. Al tocar una frontera, reinicia las fracciones y empieza el tramo siguiente en ese mismo ciclo. El guion asigna a Stan la clase 150 y lo deja caminar directamente al destino, incluso al atravesar X 100. Las demás salas conservan el movimiento anterior mientras se comprueba la escala variable y la animación.

### Dibujo durante la marcha

En el embarque, `WalkCycle` mantiene el índice de marcha separado del reloj general de la pose. Cada actualización de posición selecciona un fotograma y lo mantiene durante tres pasos de simulación. El cambio de orientación reinicia la serie. Al llegar, el actor vuelve a la pose de reposo y las pistas pausadas esperan una orden de reanudación. Los actores sin este controlador conservan la cadencia anterior. [La prueba con los cinco trajes](../research/pasos.md#capas-durante-la-marcha) lee la misma selección de capas que emplea el renderizador.

### Conversación durante el embarque

Cada actor del muelle mantiene el gesto de hablar o callar junto con el fotograma de marcha. Al recibir una acción de movimiento, las pistas que esta sustituye dejan de mostrar el gesto previo. Las capas en pausa conservan la secuencia y su reloj hasta que una orden las reanuda. Una nueva frase comienza desde su primer fotograma. Los gestos se borran al pasar a la cubierta.

Si el último cambio de animación fue empezar o terminar una frase, el siguiente cruce de zona vuelve a iniciar la marcha aunque el personaje mantenga su orientación. Esta es una excepción a la continuidad descrita en 0.62.129. [La comparación con DOS](../research/pasos.md#conversación-durante-la-marcha) cubre los cinco trajes de la escena.

## El cañón del Sea Monkey

Tras despertar en la cocina, usa el papel de la receta con el fuego. La masa en llamas aparece en la segunda fila de la última página. Recoge la cuerda y otra ración de pólvora en la bodega. En cubierta, usa la cuerda con el cuerpo del cañón y la pólvora con la boquilla. Guarda en este punto si quieres ensayar el disparo.

Con la isla a la vista y la cacerola en el inventario, usa la masa en llamas con la mecha y luego la boquilla. También puedes usar la cacerola directamente si has preparado la carga, la mecha y el fuego. Si esperas demasiado, el disparo consume la carga y la mecha. Conservas la cuerda para cortar otro trozo.

El sufijo opcional de `Supplies::encode` guarda la mecha, la carga, el fuego, el número de cortes y la máscara de objetos quemados. El lector sigue aceptando partidas sin sufijo. El guardado se bloquea mientras arde la mecha, durante la humareda y en pleno lanzamiento.

## Prueba continua desde el mirador

La prueba de CTest `recorrido` crea una instancia nueva de `lookout::Coast`, igual que la aplicación. Las únicas órdenes de juego son pulsaciones de teclas y clics. La prueba observa el estado del motor para sincronizar las entradas, identificar las opciones del diálogo y elegir respuestas en los duelos. Es una prueba de progresión. La legibilidad de las pistas, la salida de audio y los tiempos de la versión DOS se comprueban por separado.

| Tramo | Qué se comprueba |
| --- | --- |
| [Mirador](../tests/ruta_inicio.hpp) y [circo](../tests/ruta_circo.hpp) | Encargo de los piratas, provisiones de cocina y pago de 478 doblones por el espectáculo. |
| [Tesoro](../tests/ruta_tesoro.hpp) y [esgrima](../tests/ruta_esgrima.hpp) | Compra del mapa, pala y espada, excavación, pago al trol, entrenamiento, duelos y victoria contra Carla. |
| [Ídolo](../tests/ruta_idolo.hpp) | Carne con pétalo, despacho, intercambio de Otis, rescate del fondo del mar y carta del secuestro. |
| [Otis](../tests/ruta_otis.hpp) y [Meathook](../tests/ruta_meathook.hpp) | Trasvases de grog durante la marcha, liberación de Otis, pollo de goma, cable y loro. |
| [Carla y Stan](../tests/ruta_stan.hpp) y [crédito](../tests/ruta_credito.hpp) | Reclutamiento, primera visita al astillero, observación de la combinación, apertura de la caja fuerte y negociación del barco. |

[ruta_barco.hpp](../tests/ruta_barco.hpp) reúne los ingredientes, prepara la receta y dispara el cañón. Desde el vuelo, [recorrido.cpp](../tests/recorrido.cpp) y [ruta_mono.hpp](../tests/ruta_mono.hpp) usan las entradas de ratón y teclado del motor. El recorrido recoge el equipo del fuerte, abre la presa, orienta el artefacto hacia el platanero, recupera los remos, reúne los cinco plátanos, escapa de la choza y alimenta al mono. Luego abre el paso de la explanada, recoge el miniídolo, vuelve a la playa inicial para recuperar la barca y entrega el ídolo y el folleto en dos visitas al poblado.

Tras recibir la cabeza se restaura una copia del guardado y se comprueba que contiene la cabeza del navegante sin la llave. Los objetos son independientes. En la sala 25, LS 200 permite la bienvenida al haber entregado el miniídolo y LS 203 inicia SC 101 al entregar el folleto 860. El intercambio con Herman puede hacerse después. La comprobación de la llave al abrir la boca se mantiene.

La partida original continúa sin cargar esas copias. Guybrush intercambia el recogeplátanos con Herman, rema al este y abre la boca gigante. En las catacumbas la prueba identifica las cuatro orientaciones del navegante y distingue «Ir a paso» de «Ir a cueva» con el cursor. Tras cambiar de mitad comprueba la nueva orientación al otro lado de la pantalla. La partida con la tripulación contrasta el perfil con la frase del inventario. La variante con Herman usa la imagen y recurre a la frase del inventario cuando el borde de la pantalla oculta la cabeza tras el cruce. También comprueba la vuelta al vestíbulo por la entrada.

En [ruta_fantasma.hpp](../tests/ruta_fantasma.hpp) Guybrush negocia el collar, se lo pone y aborda el barco. Consigue la llave con la brújula, da grog a la rata y engrasa la puerta para obtener las herramientas y abrir la caja. Después regresa con la raíz, recibe la botella, vuelve a Mêlée, interrumpe la boda y usa la cerveza contra LeChuck. La última comprobación carga una copia y exige que se conserve el estado final.

Desde una compilación nativa de Windows, se puede repetir la prueba con `ctest --test-dir build/isla-windows-x64 -C Release -R "^recorrido$" --output-on-failure`. El diagnóstico incluye la sala, la posición, el último clic y la página del inventario.

## Dos partidas en Chromium

La prueba nativa `recorrido` se ejecuta con CTest. El objetivo opcional `prueba_recorrido` compila el mismo código para WebAssembly. Para probarlo en Chromium, activa el entorno de Emscripten, configura la compilación web habitual y ejecuta estos comandos desde la raíz con CMake y Python en la ruta de búsqueda.

```sh
python -m pip install playwright
python -m playwright install chromium
cmake --build build/isla-web --target prueba_recorrido
python tests/recorrido_web.py build/isla-web
```

El último comando admite otra carpeta que contenga `prueba_recorrido.js` y `prueba_recorrido.wasm`. Playwright sirve ambos archivos en la propia prueba. La distribución web normal los excluye.

### Seis órdenes de reclutamiento

La prueba `reclutar_meathook` de CTest recorre ambos finales empezando por Meathook. Puedes elegir otro orden con `prueba_recorrido --orden MCO`. Cada letra identifica a un personaje. M corresponde a Meathook, C a Carla y O a Otis. Para recorrer las seis permutaciones desde el mirador hasta los dos desenlaces, ejecuta desde la raíz con los objetivos nativo y web ya compilados el siguiente comando.

```powershell
python -B -X utf8 tests/tripulaciones.py build/isla-windows-x64/Release/prueba_recorrido.exe --web build/isla-web --json build/tripulaciones.json
```

Añade `--ega` para repetir la prueba con tramado EGA. Puedes omitir `--web` para comprobar solo la versión nativa. El informe guarda las ubicaciones y los ciclos de los recorridos. En cada entrada de `saves` registra el ciclo, la letra del último recluta, la suma de los valores de los miembros recuperados (Carla 1, Meathook 2 y Otis 4) y el número de interludios.

La primera incorporación activa un único interludio. La prueba comprueba que al salir de la costa de Meathook o de casa de Carla se vuelve al mapa y que al salir de la cárcel se vuelve a la calle alta. Después de cada incorporación se carga una copia en cuanto el mapa admite guardar. Se comprueban la carta, la ubicación, la tripulación y el estado del interludio. La partida principal continúa con los controles normales.

| Orden | Cambios de sala con Herman | Cambios de sala con la tripulación |
|---|---:|---:|
| Carla, Meathook, Otis | 282 | 234 |
| Carla, Otis, Meathook | 277 | 229 |
| Meathook, Carla, Otis | 279 | 231 |
| Meathook, Otis, Carla | 279 | 231 |
| Otis, Carla, Meathook | 274 | 226 |
| Otis, Meathook, Carla | 274 | 226 |

Las doce partidas suman 3.042 cambios entre ubicaciones y 179 conexiones dirigidas distintas. La cobertura se refiere a estos recorridos. Otras decisiones de diálogo, acciones opcionales y órdenes de resolución de puzles pueden producir rutas distintas.

### Cobertura de los dos recorridos

Con los dos objetivos de prueba compilados, ejecuta en Windows

```powershell
python -B -X utf8 tests/cobertura_recorrido.py build/isla-windows-x64/Release/prueba_recorrido.exe --json build/rutas.json --web build/isla-web
```

En Linux y macOS sustituye el primer argumento por la ruta al ejecutable nativo. Puedes omitir `--web` para medir solo el nativo. El JSON opcional guarda el catálogo y una lista de pares [ciclo, ubicación] por final. Los ciclos cuentan actualizaciones del juego, sin medir tiempo real.

La prueba registra `Coast::location` al inicio y tras cada ciclo, tecla y clic de la partida principal. Excluye las copias usadas para ensayar acciones alternativas en el barco. Cuenta los nombres de `Location` y los nodos de `game/rooms/bosque.json` sin duplicar el 218. Varias ubicaciones comparten fondo y algunas cinemáticas cambian el fondo sin cambiar la ubicación. El catálogo cuenta una sola vez el gimnasio compartido por la clase y la vista previa de F8. Durante la clase se pueden comprobar [los movimientos y sonidos de la máquina](../research/gimnasio.md#marcha-de-la-máquina). Un par dirigido indica dos ubicaciones consecutivas, aunque haya una cinemática entre ellas.

El informe contrasta los pares observados con los orígenes y destinos de `paths` en `game/rooms/bosque.json`. Cuenta cada sentido por separado, incluidas las salidas al mapa, al tesoro y a la casa de Carla. Si se añaden caminos paralelos al mismo destino, se cuentan juntos. El JSON incluye el número de conexiones en `forest_connections` y los pares pendientes en `forest_missing`. La clase de esgrima pasa de la sala 43 a la 60 y vuelve a la 43 al terminar. El recorrido comprueba la ubicación anterior en los dos cambios. La exploración libre del interior se reserva para F8. La prueba compara las filas 16 a 47 con el recurso de la sala 60 antes de elegir la primera réplica.

### Entradas del laberinto

Desde 0.62.199, al guardar en el poblado con los anfitriones presentes, el campo opcional `GESTURE` entre `FAVOR` y `PLAZA` conserva el índice del habitante (0 a 2) y los pasos restantes (1 a 153). Sin este campo, los [gestos](../research/aldea.md#gestos-después-de-la-promesa) comienzan por el actor 3. Salir cancela el gesto y mantiene el estado del generador compartido con el laberinto. Las versiones anteriores no leen partidas con el nuevo campo.

Desde 0.62.97 la sección `MAZE` escribe `RNG` y dos enteros sin signo de 32 bits entre el indicador de cabeza equipada y la pieza izquierda. Si los 31 bits inferiores de cualquiera de los dos registros son cero, la carga se rechaza para evitar que el registro deje de avanzar. Si en lugar de `RNG` aparece un número, se lee y conserva como semilla del algoritmo anterior, incluso si vale cero. Las versiones anteriores del motor no leen el formato nuevo.

En copias de la partida del vestíbulo, `tests/ruta_entradas.hpp` cambia únicamente el estado de los dos registros. Examina hasta 8192 estados consecutivos para reproducir cada combinación de mitades y entrada, pulsa el acceso al laberinto y recorre la primera salida señalada. Comprueba el progreso, guarda y vuelve a cargar la posición, la indicación y las piezas. Si falta un caso, la prueba falla. Los clics en estas copias usan el destino interno. Las dos partidas principales siguen las pistas visibles.

El script de cobertura reconstruye el catálogo desde `game/rooms/laberinto.json` y exige un caso por entrada. El campo `caves` separa las pruebas de las trazas de las partidas. Los cruces 905 y 906 cambian de mitad sin avanzar el contador. Una puerta correcta lo incrementa. Los pares sin cueva móvil se descartan al generar la entrada, aunque pueden aparecer al mover la cámara. Esta comprobación solo mide el primer movimiento guiado.

Con `--web` se exigen los mismos cambios en los mismos ciclos en ambas plataformas para las dos rutas y el mismo destino y progreso para cada entrada del laberinto. La comparación cubre estos dos recorridos. No comprueba por sí sola el contenido de cada escena ni la fidelidad al original.


| Pruebas iniciales | Reclutamiento | Regreso | Epílogo comprobado |
|---|---|---|---|
| Tesoro, esgrima, ídolo | Otis, Meathook, Carla | Tripulación | Herman en la playa |
| Esgrima, tesoro, ídolo | Carla, Otis, Meathook | Herman | Tripulación en la choza |

Cada partida empieza con un motor nuevo. La segunda fila exige hundir el barco, colocar otra roca y acertar al platanero. Se compara la primera frase de cada epílogo y se verifica en una copia que el guardado final conserva el destino del barco.

La prueba llama a los controles del motor y consulta su estado para elegir respuestas de diálogo. Las salidas del laberinto se eligen con [las pistas en pantalla](../tests/ruta_pistas.hpp). El recorrido en Chromium verifica el código WebAssembly. Para probar la entrada desde el navegador y el dibujo del lienzo se utilizan las pruebas de interfaz, como `tests/puente.py`.

## Presentación musical

Con F3, el botón Inicio histórico o `--historical` se reproduce primero la [sala 90](../research/sala90.md) de esta edición. Esc adelanta los saludos hasta el aviso de Intro. Espera un instante antes de pulsar Intro o tocar el lienzo. Escribe cuatro cifras con el teclado o los botones de la web. Retroceso limpia las cuatro posiciones. La cuarta cifra inicia una espera de medio segundo antes de los créditos. F3 cancela la secuencia completa. El arranque normal sigue en el mirador.

El [editor de inicio](../editor/README.md#inicio-histórico-y-prólogo) guarda los textos en `game/dialogues/sala90.json`. La prueba `python tests/sala90.py` compara las dos mitades de la cara con los PNG y comprueba la vuelta a la partida en la misma configuración que la prueba del prólogo.

Pulsa F6 o el botón Presentación en la web para suspender la partida y reproducir los créditos iniciales. Para salir, pulsa Esc, F6, haz clic o toca el lienzo. La partida se reanuda automáticamente al terminar la música. Si estás en el editor de salas o el menú de depuración, ciérralo primero. En el ejecutable puedes usar `--prologue` para arrancar con la presentación y `--reduce-flashes` para omitir los destellos. En la web se respeta la preferencia del dispositivo de reducir el movimiento.

Edita los textos desde **Prólogo · Presentación** o modifica `game/dialogues/prologo.json` para cambiar también las marcas musicales. Vuelve a compilar para aplicar los cambios. Cada entrada contiene una o varias variantes, fuente, color y posición vertical. Los saltos de línea explícitos se conservan y los textos largos se dividen por palabras. El campo `ticks` mide pasos de 1/30 de segundo. Los campos `music` y `until` son marcas absolutas del tema AD para empezar y retirar el texto. El valor cero omite esa espera. La versión actual usa las cartelas de la rama VGA rápida. La pista se edita en `assets/music/0110.json`. La [nota técnica](../research/prologo.md) describe la conversión del tiempo musical.

La prueba `python tests/prologo.py` requiere Playwright con Chromium, Pillow y el juego servido en el puerto 8138.

## Buitres del mapa de Isla Mono

En F8 selecciona Mapa de la jungla, espera diez segundos y sal por el borde superior izquierdo hacia el oeste. Los dos buitres cruzan el sector con dos segundos de separación. Al alejarse describen una espiral. Cuando se ven como puntos, el cursor sobre ellos muestra «buitre». Volver a entrar a pie después de completar la primera secuencia inicia directamente las órbitas pequeñas.

`game/cinematics/buitres.hpp` define las trayectorias y `game/cinematics/arte_buitres.hpp` usa las animaciones 0005 y 0017. El registro opcional `VULTURES` sigue a `ATLAS` en la partida. Se conservan los centros y la última posición muestreada para reconstruir el fotograma sin avanzar la animación. `python tests/atlas.py` requiere la distribución web en el puerto 8138, Chromium con Playwright y Pillow.

## Aves de la costa

En F8 selecciona «La llave y la barca» para ver los dos pájaros sobre la playa norte. La prueba `python tests/aves.py` compara su silueta y desplazamiento con el traje 17 en Chromium. Usa el juego servido en el puerto 8138, Playwright y Pillow.

`SeaBirds` en `game/cinematics/cumbre.hpp` define la zona de vuelo de cada sala. El centro de la cámara influye en el siguiente destino salvo en la presa. El campo opcional `BIRDS` va después de `ATLAS` y antes de `VULTURES` o `RIVER`. Cuando no hay aves activas solo conserva el estado del generador y el indicador de actividad.
