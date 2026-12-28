# Del saludo del mirador al primer capítulo

[Comparaciones de texto y reloj de las elecciones](fidelidad/mirador.md#87--conversaciones-y-espera-del-jugador).

Los desplazamientos son hexadecimales. Los números de sala, objeto, actor y variable son decimales. Los [listados de la edición VGA española](cobertura.csv) se encuentran bajo `src/salas/DISK_0001/LE`.

## Posición y dibujo del texto de los actores

[Fuentes del muelle](fuentes_muelle.py) ejecuta las instrucciones de configuración de SC 1, SC 149, SC 22, SC 7 y SC 17 en dos máquinas nuevas, una con las selecciones del prólogo y la otra sin ellas. SC 1 selecciona la fuente 2 en 005B. SC 22 usa la 1 para los verbos y restaura la 2 en 033A. SC 17 también la restaura en 0151 y 02B2. Los actores empiezan sin fuente propia. Al dibujar el saludo, el cartel y las frases del muelle se observa el valor 2 en 742A, 726E y 563F del segmento de datos.

La prueba `python -B research/texto_actores.py` ejecuta A309–A36E y A422–A4F2 de la edición VGA española con esa fuente ya cargada. Omite la selección de pantalla y la notificación de área modificada. Comprueba las 25 páginas del saludo, seis mensajes del cartel del muelle en cuatro posiciones cada uno y 63 textos del diálogo del vendedor con su posición y color de prueba. Las posiciones del cartel incluyen casos artificiales para probar los límites de la pantalla.

Con elevación cero y el desplazamiento inicial de −80, el centro horizontal es la abscisa del actor menos el desplazamiento de cámara, limitada al intervalo 80–240. La primera fila comienza en la altura de los pies menos 80, con un mínimo de 1. Para estas frases basta agrupar palabras hasta alcanzar un ancho máximo de `2 × min(centro, 318 − centro) − 1`. Cada línea empieza en `centro − ⌊(ancho + 1) / 2⌋` y la siguiente se desplaza nueve píxeles hacia abajo. El avance suma el ancho y el desplazamiento horizontal de cada letra. Al dibujar se omite solo el desplazamiento de la primera letra de la fila.

La prueba calcula los cortes desde el texto sin modificar y reconstruye los glifos desde el PNG y el JSON. Con el ejecutable de [marcha_sala.cpp](../tests/marcha_sala.cpp) compilado con la cabecera de recursos, la orden `python -B research/texto_actores.py build/marcha_sala.exe` compara además todos los píxeles del motor con la memoria de vídeo de DOS. Coinciden las 148 líneas y los 138.545 píxeles de voz y contorno. La máscara de DOS cubre exactamente esos píxeles. En C++ el texto se dibuja encima del actor.

La oferta del mapa contiene un salto explícito FF 01 en LS 218 de la sala 35. El ensayo comprueba los bytes de esa frase en el guion. En el JSON se representa con un salto de línea y el carácter 0F con ™. La prueba aísla el texto sobre fondo uniforme. No valida qué actor dice cada frase ni la visibilidad mientras se desplaza la cámara.

## El saludo en la sala 38

LS 200 inicia LS 203 en 0054 durante la primera visita. El [mirador](../game/rooms/mirador.hpp) usa una corrutina y el [bucle de plataforma](../engine/platform/main.cpp) actualiza el juego 30 veces por segundo. Cada ciclo nominal abarca seis unidades y dura tres pasos. Las [pausas explícitas](reloj_guiones.md) esperan hasta que el contador sea negativo. El constructor inicia la primera pausa sin consumir un paso.

| LS 203 | Acción en el listado | Espera en el motor |
| --- | --- | --- |
| 000A–0018 | Espera 60, inicia el sonido de la variable 85 y camina a (257,92). | 33 pasos y luego hasta terminar la ruta. |
| 001C–0020 | Orden 246, de frente, y espera 30. | 18 pasos. |
| 0024–0030 | Poses 7 y 8, cada una seguida por una espera de 30. | 18 pasos por pose. |
| 0034–0046 | Pose 5 y orden de caminar hacia el objeto 498. Tras llegar se orienta y saluda. | Sin pausa adicional tras la pose 5. Se espera a que termine el camino. |
| 0089–00D1 | El vigía reacciona al saludo y el protagonista aclara dónde está. | Las páginas avanzan con el diálogo. |
| 00D3–00D9 | El vigía se vuelve hacia el protagonista. Dos instrucciones `breakHere` preceden a la respuesta. | Seis pasos antes de «¡Ah!». |
| 023F–0255 | El protagonista camina a (244,106), el vigía se gira, termina la ruta y se espera 60. | 33 pasos después de llegar. |
| 02C0–02C5 | El protagonista camina a las escaleras, objeto 494. | Hasta terminar la ruta. |

El [diálogo editable](../game/dialogues/mirador.json) contiene 12 intervenciones y 25 páginas. El guion intercala esperas de mensaje. El tiempo de lectura automático se calcula por página. Se puede hacer clic para avanzar una página.

## Comprobación reproducible

Desde la raíz, con la copia local, las dependencias de análisis y la prueba nativa compilada, ejecutar

```powershell
python -B research/esperas.py
python -B research/reloj_mirador.py --motor build/isla-windows-x64/Release/prueba.exe
```

El [inventario](esperas.py) coteja los 1.649 listados con los bloques originales. Hay 614 pausas literales en 156 bloques. El total cuenta instrucciones distintas, aunque una rama nunca se ejecute. No incluye esperas variables, consultas de sonido ni esperas de movimiento.

El [ensayo](reloj_mirador.py) ejecuta rutinas aisladas de la imagen descomprimida, sin dibujar píxeles. En 008BF se fija una base de 60. SC 1 en 0655 y 065A fija el incremento inicial en 9 menos 6. En 0A422 se carga la base y en 0A5B7 se suman tres unidades por carácter impreso, incluidos los espacios. El salto de línea no suma. En 00423 se restan seis unidades por ciclo nominal y se limita el resultado a cero. La prueba de 0A3DB deja continuar al llegar a cero.

SC 7 en 000A configura el texto centrado sobre el personaje. Con la cámara fija, 0A353 limita el centro horizontal a 80–240. En 0A43F se duplica la menor distancia del centro a 0 y a 318. La medición empieza en uno. Para las posiciones horizontales 154, 107 y 244 el motor admite 307, 213 y 155 píxeles. Las páginas 2, 4 y 13 ocupan dos líneas. Las páginas 14 y 22 ocupan tres. Los contadores suman 509 ciclos, equivalentes a 1.527 pasos de lectura automática.

**Alcance de la medida.** Para el saludo se cotejaron 509 ciclos de mensajes, los ajustes de velocidad y las marchas por separado. [La comparación de texto](fidelidad/mirador.md#87--conversaciones-y-espera-del-jugador) verifica 112 páginas con las posiciones del hablante y otras 2.765 páginas únicas con posición y tinta controladas. En este segundo conjunto coinciden los cortes y los 3.868.598 píxeles de 3.352 filas. El [contador general](../engine/dialogue/dialogue.hpp) conserva el texto y permite descontar tanto los saltos explícitos como los espacios sustituidos al ajustar las filas. Estas sondas inyectan posiciones y no observan en una misma partida cada reanudación tras mover la cámara o al cambiar el ancho disponible. Las páginas con controles dinámicos tampoco forman parte de esa comparación.

### Control de velocidad

**Comparación directa y corrección.** Ejecutar `python -B research/velocidad.py` para repetir las 40 combinaciones de tecla, nivel y contador de texto en curso. En 00FC7, con DS:3952 a cero, los códigos 2D y 2B van a 010E4 y 010F8. El primero suma una unidad a DS:777A hasta nueve y el segundo resta una hasta cero. DS:5978 permanece intacto con los dos valores ensayados, 0 y 219. En 01104 se prepara una barra de diez posiciones con la marca en 9 menos el coste por carácter.

[La sonda](velocidad.py) ejecuta la creación de pantalla en 00C8C, el dibujo en 012A0, el trazado de texto en 0A062 y los dos intercambios de píxeles VGA en 13BED. El primero escribe el aviso y guarda los índices anteriores. Al cierre se restauran los 64.000 índices de la imagen de prueba. En cada dibujo se verifica que las filas exteriores quedan intactas. Las [huellas de referencia](fidelidad/avisos.json) se calculan sobre los 3.840 índices de la franja, por filas de izquierda a derecha. `python -B research/velocidad.py --escribir` las regenera desde la copia de disco.

| Elemento | Resultado en la copia VGA |
| --- | --- |
| Pantalla 3 | X de 0 a 319, Y de 80 a 91. Fondo 0, bordes superior e inferior de color 9. |
| Velocidad | Texto original en inglés de DS:02CE, fuente 1 a partir de (68,82). Los bordes y la etiqueta suman 988 píxeles de tinta 9. |
| Barra | Diez glifos desde X=169. El 0B dibuja la línea de dos píxeles en Y=85 y 86. El 0C marca el nivel n con cinco columnas en X=169+5n, de Y=82 a 89. |
| Versión | SC 20, 0011. La cadena 28 de SC 1 en 0081 ocupa un renglón desde (8,82). Hay 1.214 píxeles de tinta 9, incluidos ambos bordes. |

**Duración y entradas.** En 01127 se llama a 012A0 con color 9 y plazo 90. Tras mostrar la franja, 013EF suma 4 × 90 al contador DS:2ED0 y 0141D mantiene el bucle mientras el contador sea menor o igual que ese límite. La salida se produce en el incremento **361**. El [reloj de AdLib](reloj_guiones.md#del-reloj-al-guion) da 361 × 2 × 2.521 / 1.193.182 segundos, unos 1.525,47 ms. El [motor](../engine/graphics/notice.hpp) redondea hacia arriba a 1.526 ms. Antes usaba el aviso de estado de 2.400 ms y dejaba correr los guiones.

- Si se pulsa otra vez en el incremento 57, se restaura la imagen y la segunda barra se cierra en 418. En otra ejecución aparecen los niveles 7, 8 y 7 al pulsar +, + y − en 0, 17 y 39. La tecla A en 90 cierra el indicador y llega a DS:21DA. Los botones izquierdo y derecho por separado en 31 mantienen la barra hasta 361 y dejan pendiente la marca del ratón.
- Ctrl+V activa SC 20 con el valor 22. En 0A04A la versión usa FF como plazo y pasa a 00F0C. Permanece hasta una entrada. Se midió el cierre al pulsar A tras 730 incrementos o cada botón del ratón por separado en 31. SC 20 devuelve cero en la variable 105. Se ensayó también el código 65 sin Ctrl+V y no hubo aviso.

**Límites.** Se usa una imagen de prueba con índices variables y el recurso 901.LFL de la copia local. La sonda reserva memoria para la pantalla, precarga la cadena 28 y sustituye los dispositivos físicos. Inyecta un incremento del reloj por consulta del teclado y parte de DS:2ED0=12. La condición de salida se mide directamente. El tiempo en milisegundos se calcula con el divisor del controlador, sin medir la fase inicial de la interrupción, el refresco del monitor o la latencia del dispositivo.

**Comparación con el motor.** La orden `python -B research/velocidad.py build/isla-windows-x64/Release/prueba.exe` vuelve a ejecutar las rutinas anteriores y solicita a [la prueba nativa](../tests/mirador.cpp) el volcado `--avisos`. Coinciden los 42.240 píxeles de los diez niveles y la versión. El ensayo de reloj del motor acepta 1.525 ms y cierra a los 1.526 ms, tanto en el primer ajuste como al renovar el plazo. La versión sigue abierta a los 90.000 ms de reloj simulado.

**Pruebas web.** Con el paquete servido en `http://127.0.0.1:8138/`, ejecutar `python -B tests/presentacion.py` y `python -B tests/version_vga.py`. Ambas pruebas [reconvierten las capturas a índices](../tests/avisos.py) con la paleta del mirador, cotejan la franja con las huellas de la copia VGA y exigen recuperar los 64.000 píxeles de la pantalla en pausa.

- [Presentación](../tests/presentacion.py) recorre las diez posiciones y los dos extremos. Mide desde la última tecla de ajuste hasta la primera captura restaurada, con una tolerancia de 1,23 a 2,15 s para el navegador. Comprueba también que Espacio llega al juego para reanudarlo y que un clic durante la barra lleva al personaje a (272,87) después de cerrarse.
- [Versión](../tests/version_vga.py) verifica que la franja sigue visible tras 2,7 s y se retira con Espacio, clic izquierdo, clic derecho o la tecla de restar. La pausa y el nivel 6 se conservan.

## Dos saltos distintos

1. **Esc durante el saludo.** LS 203 establece el punto de salto en 0005–0007. El destino 02C9 es común al salto y al final normal. Allí se limpia el mensaje, se pide la pose 5, termina la cinemática y en 02D3 se ejecuta la acción 10 del objeto 494. La acción usa la entrada general de OC 494 en 0025. La entrada 0024 corresponde al verbo 90.
2. **Esc durante la portada.** La sala 96 tiene su propio punto de salto en LS 200, 0004–0006. El destino 0017 detiene el sonido. A continuación se devuelve el control y se entra en el muelle por el objeto 435 de la sala 33 hacia (346,133).

En OC 494, 0025–0057 contempla desvíos de la historia hacia la sala 83 al superar las tres pruebas. Durante la presentación inicial se llega a 005F. Si el bit 395 está apagado, se marca y se carga la sala 96. En los descensos posteriores, 006E lleva directamente a la sala 33 cuando no hay un desvío. [Coast::descend](../game/rooms/costa.hpp) comprueba primero el desvío del muelle y conserva la primera portada mediante `chapterShown`.

**V durante la presentación** permite explorar el mirador sin bajar las escaleras. Es una función de prueba del motor. El salto de LS 203 continúa hacia el capítulo. La tecla **M** queda reservada al sonido.

## Portada de la sala 96

EN ejecuta el guion 17 con el parámetro 1, fija la pantalla de 0 a 200 en 0006 e inicia LS 200 en 000C. El motor muestra el fondo completo y la paleta de la sala 96 con la cámara en cero. [El generador](../tools/recursos.py) incorpora ambos recursos junto con el tema 104.

LS 200 oculta el cursor y desactiva la entrada normal. En 0009–0012 inicia el sonido indicado por la variable 81 y consulta si sigue sonando. SC 1 de la sala 10 asigna a esa variable el tema 154 si la tarjeta de sonido vale 4 y el 104 en la otra rama (041C, 0437 y 0499).

**Entrada y cursor, corregidos y comparados.** `python -B research/cursor_capitulo.py` ejecuta la [sonda](cursor_capitulo.py) sobre la copia local. SC 17 con argumento 1 guarda los grupos de verbos 1–13, 101–108 y 100, y detiene SC 23 en 0099. Se verifica el recorrido con la tabla de verbos vacía y sin verbo resaltado. Se comprueba el estado de entrada en 4FDE y el de cursor en 622E junto a sus variables 779A y 7798. En los desplazamientos 0000, 0002, 001C y 001E, los pares entrada y cursor pasan por (0,1), (0,0), (1,0) y (1,1). La salida de salto de 0006 y la consulta terminada confluyen en 0017.

[El motor](../engine/platform/main.cpp) oculta el puntero sobre la cartela y lo devuelve al pasar al muelle. Se conserva visible fuera de la zona de juego, al perder el foco y durante la pausa, el menú o el prólogo. [La prueba de Chromium](../tests/presentacion.py) comprueba el cursor sobre el lienzo y los botones, la pausa, F6, F8, el reinicio, Esc y el final automático. [La prueba web de la bajada](../tests/web.py) confirma que el control no se devuelve durante la marcha y permite guardar en (346,133), con cámara 184. El [trayecto](fidelidad/mirador.md#29-y-199--seguimiento-texto-y-desplazamiento) ocupa 86 ciclos de LS 202.

**Límite de audio.** La sonda comprueba los temas 104 y 154 según la tarjeta e inyecta los dos resultados de la consulta de sonido. [La medición de AdLib](fidelidad/sonidos.md#r197-y-r198--banco-de-sonido-y-eventos) da 405.037 muestras del tema 104. El motor calcula la primera consulta posterior al fin, en el paso 276, aunque no haya dispositivo de audio. [Costa](../tests/costa.cpp) prueba ese límite. La variante 154 no se reproduce en esta portada. Separar el reloj de las consultas y la salida de audio no mide la latencia física entre la última muestra y la primera imagen del muelle.

## Caminatas de la introducción

SC 1 en 0E37 coloca al protagonista en (320, 72). El [ensayo](profundidad.py) parte de esa posición en la zona 4. Carga BX y SA por separado y entrega a BD0C los destinos de LS 203 sin proyectarlos. El bucle B81C–B83D ejecuta cada ciclo. Al entrar en C0BE se leen las coordenadas del siguiente tramo en la pila. Se conserva la misma instancia para las cuatro órdenes, sin simular los gestos ni el diálogo intermedio.

| Orden | Destinos que recibe C0BE | Ciclos | Zona al parar |
|---|---|---:|---:|
| 0011 | (257, 92) | 12 | 4 |
| 0038, objeto 498 | (258, 91), (243, 106), (199, 106), (154, 106) | 19 | 0 |
| 023F | (199, 106), (244, 106) | 11 | 2 |
| 02C0, objeto 494 | (233, 115), (256, 166) | 30 | 3 |

Al terminar la primera orden, 4F55 conserva 4 y 3109 contiene 1. Si se calcula de nuevo la zona por proximidad en (257, 92), se pierde el primer tramo hacia el vigía. El motor mantiene el área de partida para esa segunda orden. La comprobación cubre las posiciones y los destinos a 30 Hz. La exploración libre utiliza ahora la misma regla de cruce.

## Cruce de zonas

En BD8A se prueba primero si el nuevo destino sigue dentro de la zona de destino anterior. En BEF0 se consulta la conexión que conduce a la zona solicitada. C598 recorre los lados de la siguiente zona y, para cada lado, los de la zona actual. Un lado puntual puede conectar dos caminos. Dos segmentos de longitud positiva que solo se tocan en un extremo no forman un paso.

Para una frontera vertical, C7E6–C88E proyecta la altura de cruce hacia el objetivo si esta es la última frontera. En caso contrario usa la altura actual. C8C3–C961 hace lo mismo con la abscisa en una frontera horizontal. El producto intermedio conserva los 16 bits bajos con signo y la división trunca hacia cero. Si la proyección cabe en el intervalo común y es la última frontera, el actor va directo al destino. En los demás casos se recorta el valor al intervalo y se inicia un tramo hacia ese punto.

En C381 se comprueba la pertenencia a la zona siguiente antes de aplicar el paso. La posición final por sí sola no indica siempre qué zona conservará la siguiente orden. Al encadenar dos tramos se vuelve a consultar la escala en el punto de cruce. Cuando el primer avance del tramo final alcanza el destino, el actor conserva la orden hasta el ciclo siguiente.

[La prueba de fronteras](fronteras.py) lee BX, contrasta sus esquinas con los mapas editables y ejecuta C598 con ocho combinaciones de extremos y centros por enlace. Los centros son muestras geométricas y no presuponen que se pueda caminar hasta ellos. La prueba de marcha encadena ida y vuelta sin recolocar al actor entre las dos órdenes. Compara las coordenadas de cada ciclo con la exploración del mirador. Incluye una cuadrícula de 55 clics por origen con destinos dentro y fuera de los caminos. No evalúa la orientación.

## Clics fuera del camino

BD8A comprueba primero si el punto sigue en la última zona solicitada. CAE2 recorre las zonas en orden descendente y prueba sus límites en D17A. Un punto puede pertenecer a un segmento de anchura cero. Si queda fuera, CCAC prueba los cuatro lados por orden y conserva el primero en caso de empate. D104 limita la distancia al cuadrado a 65.535. El original descarta candidatos por rectángulos de 30 y 80 píxeles antes de abrir la búsqueda. El motor calcula el mínimo sin esos dos filtros.

CE06 intercambia los ejes cuando la pendiente absoluta es mayor o igual a uno. Calcula la intersección con divisiones enteras sucesivas y la recorta al segmento en D075. Por ejemplo, al pulsar en (271, 81) la zona 4 devuelve (272, 87). Redondear al final de una proyección en coma flotante daba (273, 86).

[El ensayo](destinos.py) ejecuta CAE2 para el protagonista ordinario en los 46.080 puntos del mirador. Añade muestras de esquinas, su entorno y una cuadrícula en los demás mapas BX. Contrasta tanto el identificador de zona como las coordenadas. No incluye las clases especiales que ignoran los caminos ni cambios de banderas durante la marcha.

En 07A5 de SC 1, `SetScreen(0,144)` deja la escena en la fila cero, también durante el saludo. La [sonda de arranque](fuentes_muelle.py) decodifica las 40 columnas de BM del mirador con 4566 y comprueba los 46.080 índices del fondo en ambas páginas de vídeo. [Mirador](../game/rooms/mirador.hpp) aplica este origen al fondo, los personajes, el texto y el clic. [La prueba de Chromium](../tests/presentacion.py) envía el clic por el lienzo y comprueba la posición guardada. La prueba aislada usa las mismas coordenadas.

## Interrupciones de la marcha

En BDD6–BDFD, si el actor ya está caminando y la orden conserva el destino proyectado y la orientación solicitada, la ejecución vuelve sin sustituir el tramo. En BDFF–BE22 ocurre lo mismo al señalar los pies del actor sin pedirle que gire. Los clics normales del mirador no fuerzan una orientación final. Una orden distinta sustituye el destino y conserva la zona actual.

[El ensayo de desvíos](desvio.py) parte de diez trayectos con las cuatro orientaciones iniciales. Después de cada ciclo previo a la llegada guarda registros y datos del actor. Desde el mismo estado ejecuta doce segundas órdenes, incluidas la repetición del destino, la posición actual, el regreso al origen y varios puntos de cruce. Las posiciones señaladas se proyectan antes de comprobar si coinciden. El ensayo compara las coordenadas y la orientación después de cada ciclo hasta que termina la orden.

Un caso límite parte de (160, 106) hacia (309, 74). Tras el primer ciclo se ordena ir a (199, 106). C0BE recibe ese punto dos veces, primero como límite entre las zonas 0 y 2 y después como destino. La posición ya es definitiva en el quinto ciclo desde la segunda orden. El estado de marcha pasa de 8 a 0 en el sexto, sin girar.

La prueba con el navegador envía cien clics consecutivos hacia (175, 106) y comprueba la posición guardada. No se simulan las interrupciones de teclado ni las órdenes con orientación explícita de los guiones en este ensayo.

## Giro al llegar

SC 2 espera al actor después de caminar hacia un objeto en 01D9 y 02DE. El controlador 8184 llama a AC42 para leer los dos bits de orientación y proyectar el punto de acceso. La orden de marcha empieza en BD0C. Si el personaje ya ocupa ese punto, BE1D–BE3E puede iniciar el giro sin desplazamiento. Si camina, BFE8–C009 compara la dirección solicitada con la calculada para el último tramo. En un tramo muy corto la pose visible aún puede ser intermedia.

El estado 4 de la marcha mantiene la orden pendiente. C014–C05A calcula una dirección por ciclo y llama a D80A para cambiar la pose. Cuando la dirección calculada coincide con la visible, el ciclo libera al actor. Por ejemplo, al mirar al vigía desde (154, 106) con Guybrush orientado a la derecha, el protagonista mira al frente en el tercer paso de 30 Hz y a la izquierda en el sexto. El texto se habilita en el noveno. La posición permanece fija.

[El ensayo de giros](giro_mirador.py) prepara el traje 1, la tabla SA y las zonas BX de la sala 38. Para los objetos 494, 496 y 498 contrasta también el destino y la orientación de AC42. Incluye cinco puntos de partida, cuatro orientaciones iniciales y pruebas de giros sin desplazamiento, tramos cortos y pendientes. Compara las coordenadas, la orientación y si la orden sigue activa tras cada ciclo. Las acciones de SC 2 posteriores a la espera y la interrupción de un giro por otra orden quedan fuera de este ensayo.

## Órdenes durante un giro

[El ensayo de interrupciones](interrumpir_giro.py) guarda los registros y los datos del actor antes de ejecutar B81C cuando el estado de marcha es 4. Desde el mismo estado entrega una nueva orden a BD0C. Incluye giros en el sitio y al terminar de caminar, el destino anterior, tres puntos de la sala y las cuatro orientaciones finales además de la marcha sin orientación obligatoria. Se comparan las posiciones, la orientación y el momento en que se libera al actor.

Cada ciclo de DOS corresponde a tres pasos del motor a 30 Hz. Para cada orden se compara la misma secuencia original con la orden entregada en C++ tras cero, uno y dos pasos del ciclo. El primer avance consume solo los pasos restantes y los siguientes vuelven a durar tres. Las tres variantes prueban cómo adapta el motor la entrada al reloj del juego. En DOS se ha muestreado una sola vez por ciclo. La comparación no mide cuándo el ratón físico entrega los eventos al intérprete.

En la interacción con el vigía, repetir Mirar en cada paso conserva el cambio de pose y el momento de la respuesta. Pulsar sobre los pies cancela la descripción pendiente. Mientras continúa el giro se impide guardar, igual que durante un desplazamiento.

## Regreso al mirador

El barranco del muelle (OC 435) ordena entrar por las escaleras 494 y caminar hasta (244, 106). El puesto del mapa (OC 868) elige el camino 496 y pide (228, 141). En el segundo caso el destino se proyecta en la pendiente.

[El ensayo](entradas_mirador.py) parte de 7BBA con el objeto ya localizado en la nueva sala. La rutina AC42 calcula el acceso. BA26 coloca al actor y B97E ajusta su zona y escala. Si el guion de entrada no ha colocado al protagonista ni ha cambiado su orientación, 7BF1–7C10 invierte el bit inferior de la dirección del objeto. Así se entra mirando hacia el interior. Se omite el seguimiento de cámara y se reanuda en 7C34 para entregar la orden de marcha sin orientación final.

| Origen | Entrada y orientación | Última posición y orientación | Ciclos |
|---|---|---|---:|
| Muelle | (256, 166), de espaldas | (244, 106), de espaldas | 30 |
| Mapa | (312, 73), izquierda | (242, 134), frente | 32 |

La prueba nativa pulsa cada salida desde su sala y registra posición y orientación al entrar y tras cada ciclo. Se compara con las cuatro orientaciones anteriores en el ensayo aislado de DOS. El alcance comienza una vez localizada la entrada. No mide la carga de recursos, el fundido ni la espera previa al cambio de sala.
