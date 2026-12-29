# Entradas del mapa, carpa y trayectos de esgrima

Esta ampliación de [las comprobaciones de duelos](cierre-duelos.md) combina observaciones de partidas completas, ramas de esas partidas en la copia local, sondas del código de la copia y regresiones de Isla. Las cifras se refieren a los archivos enlazados.

## D038. Vuelta al mapa de Mêlée

**Corregido**. En la copia local el regreso desde la sala 52 activa OC 623 y `loadRoomWithEgo(867,85,-1,-1)`. El programa coloca al actor en (132,87), dirección 0, caja 22. Isla conservaba la orientación anterior, 1. Se corrigieron los accesos por objeto en [Costa](../../game/rooms/costa.hpp) y [la colocación en el mapa](../../game/rooms/isla.hpp). Los accesos por coordenadas del puente y las reanudaciones de duelos tienen otra lógica.

**Comparación directa**. La [sonda de entradas](../recorrido_vga_mapa.py) lee la posición de seis puntos de control tras cobrar y repite desde `doblones.estado` los dos clics de vuelta al mapa. Hay cuatro pares distintos de registros aleatorios en esas seis partidas. La [traza de cada regreso](../recorrido_vga_mapa.json) guarda cuadro, sala, sala del actor, X, Y, orientación, caja, traje y movimiento. En `inicio` la lectura previa a la colocación todavía es (274,107) con dirección 1. En el cuadro 72 864 el actor ya está en (132,87) con dirección 0. Se conserva hasta el 73 688. La restauración del núcleo avanza un cuadro y por ello se registra por separado la marca de la partida sin interrupciones.

**Coincide**. Al contrastar [la acción de Isla](../../tests/ruta_circo.hpp) anterior al clic (66,124) del paso 18 004 con el cuadro 73 577 de la copia local coinciden posición, dirección, cámara e inventario visible (497, 331 y 378). La escena difiere en 24 píxeles a seis bits por componente y el panel en cero. Es una medición de ese momento, independiente de la comparación de sala 51 de [la carpa](../recorrido_vga.md#carpa-del-circo).

| Objeto de entrada | Salidas | Punto solicitado | BA5F / BA66 | B9A4 / B9AB | Dirección | Caja |
| ---: | --- | --- | --- | --- | ---: | ---: |
| 865 | 597 | 219,21 | 219,21 | 219,21 | 0 | 0 |
| 866 | 668, 719, 727 | 72,87 | 72,86 | 71,86 | 2 | 18 |
| 867 | 623 | 133,87 | 132,87 | 132,87 | 0 | 22 |
| 868 | 496 | 77,119 | 77,119 | 77,119 | 1 | 16 |
| 870 | 679 | 206,147 | 206,146 | 206,146 | 2 | 35 |
| 871 | 593, 595 | 274,107 | 274,107 | 274,107 | 2 | 42 |

**Contraste de rutina**. Se verifican nueve órdenes en OC y se ejecuta 7BBA hasta 7C29 con el índice de objeto resuelto y las tres zonas ocultas del camino de Carla cerradas. Las cuatro orientaciones previas por cada una de las seis entradas dan el mismo resultado. El frente del actor es la dirección del objeto con el bit inferior invertido. Las dos proyecciones sucesivas se distinguen en la entrada 866. En una rama jugada se obtuvo (71,86) al volver directamente desde la sala 218. La salida desde la casa o el tesoro añade LS 203 y una marcha posterior que termina en (72,86).

**Regresión**. [Isla](../../tests/isla.cpp) compara las 24 colocaciones, incluidas las cajas y la ausencia de desplazamiento pendiente. También verifica la salida de la sala 52 después de restaurar una partida. Se terminaron los dos recorridos predeterminados y se reprodujeron sus entradas sin alterar las cuentas del reloj. Frente a los tiempos históricos de 1.3.3, el recorrido de Herman llega a la ubicación 50, sala 218, en el paso 108 743 en vez del 108 741. La diferencia se mantiene en +2 hasta la última de las 276 ubicaciones. En tripulación coinciden las 227 ubicaciones y sus pasos. El comprobador de la referencia histórica sigue señalando el desfase de Herman. El registro independiente repitió los 5 315 y 5 138 eventos, respectivamente.

```powershell
python -B -X utf8 research/recorrido_vga_mapa.py build/mapa-vga.json build/registro/inicio --motor build/isla.exe
```

El ejecutable se compila desde `tests/isla.cpp`. La carpeta de entrada debe proceder de `captura_vga.py --estados` e incluir `doblones.estado`, `postcirco.estado` y `postcirco.json`. Pueden añadirse más carpetas. Sin carpetas se cotejan las rutinas y la prueba nativa.

## R103 y R121. Inventario y casco en una partida jugada

**Corregido**. Desde el primer mapa con carne, cacerola y pescado, [el recorrido de la carpa](../recorrido_vga_carpa.py) recoge el pollo de goma, habla con Otis para activar el bit 420 y recoge el pétalo del bosque. Después de volver al mapa se cruza con un viajero en el camino y pide prestados dos doblones. Al entrar en el circo solicita la demostración. Las [seis entradas visibles](../recorrido_vga_carpa.json) son 497, 331, 333, 378, 391 y 670. Se obtienen con acciones de teclado y ratón. Después se restaura la misma instantánea para cada prueba.

| Uso | Casos | Resultado observado |
| --- | ---: | --- |
| Mismo objeto dos veces | 5 | Se cancela la selección sin mensaje. |
| Usar el pétalo con carne o pescado en ambos órdenes | 4 | El dueño de 670 pasa de 1 a 15 y desaparece el pétalo. Se sustituye el nombre visible de la comida. La clase 134 de la carne cambia solo al condimentar la carne. |
| Parejas incompatibles | 21 | El protagonista dice «Eso no parece funcionar.» y ya puede combinar otros objetos. |
| Mirar seis objetos | 8 páginas | El pollo de goma ocupa tres páginas y bloquea la entrada. Durante las otras cinco descripciones se puede pulsar U y combinar la carne con el pétalo. |

La cacerola usada en primer lugar activa la prueba del casco directamente. Las otras cinco selecciones iniciales conservan la clase 129, 130 o 131. [Costa](../../game/rooms/costa.hpp) descartaba el pollo y el dinero como primer objeto y silenciaba la negativa. [El circo](../../game/rooms/circo.hpp) ahora conserva la entrada durante las frases interrumpibles.

**Coincide**. Con [la prueba nativa de pueblo](../../tests/pueblo.cpp), las 30 parejas y las ocho páginas coinciden. En la evidencia, cada uso indica los dos objetos, la clase de Usar, el resultado, el dueño final del pétalo, el indicador de carne condimentada, la huella de la frase y la del nombre, con cero para campos que no aplican. Las frases de rechazo y las ocho páginas se cotejan en el rectángulo [32,320) × [48,82) de 9 792 píxeles VGA. Se compara aparte la forma de los cuatro nombres condimentados en 144 × 8 píxeles, sin el puntero. La sonda reconstruye el nombre en una fila aislada de Isla. Esto permite distinguir el texto de la disposición completa del inventario.

**Coincide**. En [la sonda de controladores](../recorrido_vga_saltos.py) se llega a la entrega con tres objetos. Usar la cacerola, darla a Alfredo y darla a Bill se probaron por separado hasta volver a la sala 52. [Las tres rutas](../recorrido_vga_saltos.json) registran Var[32] en el orden 209 → 14 → 200 → 14 → 4, las ranuras activas de LS 200 y LS 203, la retirada de la cacerola y el ingreso de 478 doblones. La lista de entregas recoge el cuadro, el número de guion y el desplazamiento decimal.

**Limitación**. Ninguna de las tres rutas ejecutó LS 210 en una ranura observada. Tomar muestras después de cada cuadro no descarta una llamada y retorno dentro del mismo cuadro desde otro guion. Las descripciones de otros objetos que no se consiguieron en este recorrido conservan el [contraste de OC y las pruebas nativas previas](cierre-duelos.md#r103). Las instantáneas de la máquina no acreditan el guardado del jugador.

## R103. Movimiento y presentación de los hermanos

**Corregido**. Antes, los hermanos avanzaban dos saltos por paso y la oferta esperaba a que se agotase el tiempo de lectura de todos los mensajes. En LS 208 el intervalo 1 permite actualizar los dos actores con mucha frecuencia, pero el tiempo de presentación depende de la velocidad de la máquina. Se midieron los cuadros entre la primera y la última posición completa. El siguiente cuadro puede capturar el instante intermedio entre las escrituras de ambos actores. La sonda conserva esas muestras y compara las posiciones emparejadas.

| Perfil de ciclos del núcleo | Cuadros de vídeo entre primer y último salto | Tiempo a 70,0863 Hz | Cuadros desde Var[32] = 14 hasta recuperar el control |
| ---: | ---: | ---: | ---: |
| 2 000 | 53 | 0,756 s | 3 111 |
| 2 750 | 38 | 0,542 s | 3 164 |
| 4 000 | 25 | 0,357 s | 3 148 |

Son tres arranques independientes, sin restaurar estados de otro perfil. En otras seis partidas del perfil de 2 750 se midieron 38 o 39 cuadros. [La implementación](../../game/rooms/circo.hpp) espacia los catorce saltos con nueve pasos por siete intervalos. Los presenta entre los pasos 28 y 45, desde (108,112) y (127,112) hasta (212,138) y (283,138). La diferencia máxima de inicio de cada posición fue 1,10 pasos frente a las seis partidas. Guybrush mira al frente en el paso 50, frente a los 117 o 118 cuadros de la copia local. Las [pruebas de pueblo](../../tests/pueblo.cpp) verifican los catorce saltos, los giros y que no se acepte otra decisión antes de la oferta.

**Corregido y comparado**. LS 207 entre 045C y 0798 imprime 19 frases con pausas de 60 unidades. Dos incluyen ocho cesiones adicionales. Desde 079C espera los mensajes y en 07E7 añade una pausa tras señalar el cañón. Se recuperó también el giro de la cabeza hacia el hermano que habla. [El registro](../recorrido_vga_saltos.json) compara 27 recortes de texto de 288 × 34 píxeles y 27 del protagonista de 36 × 55. La copia local se muestrea trece cuadros después de cada impresión. En Isla se toma el primer paso de cada frase. Coinciden las 54 huellas a seis bits por componente.

**Limitación**. A velocidad de lectura 6, Isla recupera el control en el paso 1 310, a 43,67 s. La referencia de 2 750 tarda entre 3 164 y 3 168 cuadros, entre 45,14 y 45,20 s. Se mantienen los ciclos nominales del reloj de guion de Isla en las pausas de diálogo. Los cuadros de la copia incluyen los costes de presentación del perfil de prueba. El registro no permite extrapolar la duración a otro equipo. Antes de este cambio la ruta automatizada de Isla separaba las dos decisiones por 1 915 pasos, unos 63,8 s.

```powershell
python -B -X utf8 research/recorrido_vga_carpa.py build/registro/inicio build/carpa-vga --motor build/pueblo.exe
python -B -X utf8 research/recorrido_vga_saltos.py build/saltos-vga.json build/registro/inicio --perfiles --motor build/pueblo.exe
```

El ejecutable se compila desde `tests/pueblo.cpp`. La carpeta de entrada requiere `mapa.estado`, `circo.estado` y `opcion1.estado` de `captura_vga.py --estados`. Pueden añadirse más carpetas en la segunda orden. Se contrastan las carreras de todas ellas y las ramas de conversación y entrega de la primera.

## R57 y R117. Banderas y luciérnagas con el azar de una partida

**Comparación directa.** La [sonda](../recorrido_vga_azar.py) lee la copia local durante 35 entradas físicas. Seis partidas acceden desde el mapa a la sala 52 y a la 218. Otra secuencia atraviesa 23 salidas del bosque, con el mapa 449 en el inventario. Se cubren las 20 variantes de LF 58. Las [firmas](../recorrido_vga_azar.json) contienen los dos registros previos a EN, clic, posición de reposo, estados inicial y final y una huella por traza. Las seis partidas de arranque aportan dos estados de azar distintos en 52 y tres en 218. Se cuentan todas las capturas, incluidas las repeticiones.

- **Coincide.** En 52 se cotejan simultáneamente los estados de 624–629 y los dos registros tras cada uno de 1.080 ciclos. En el bosque se cotejan posición, destino, velocidad, contador de marcha y fase de luz de los actores 3 y 4 en 5.249 muestras, incluida la entrada. Para la fase se leen el traje y la posición de ejecución de LS 202. Los 10.498 estados observados se reparten entre 4.976 ocultos, 392 encendidos iniciales, 751 tenues, 3.664 destellos y 715 apagados en curso. Se comprueba cada muestra entera en orden temporal y con SC 156 activo. Var[100] coincide con su sorteo en los 6.323 ciclos que lo incluyen.
- **Corregido.** [LS 200](../../game/rooms/isla.hpp) y [LS 201/202](../../game/rooms/luciernagas.hpp) usan el azar compartido. En las transiciones observadas el primer descuento del retardo fue de 15 unidades. Al asignar traje, incluso al volver a asignar el 114, se interrumpe el desplazamiento. En la segunda muestra de 218 el actor 4 se queda en (265,81) en el ciclo 7 y el 3 en (180,115) en el 8. Antes seguían moviéndose y se sorteaba tarde el destino siguiente. La [regresión nativa](../../tests/isla.cpp) comprueba esos puntos, la pausa del cambio de brillo y los dos registros al ciclo 21. [Marcha aislada](../marcha_melee.cpp) mantiene el primer retardo fuera de sus diez ciclos para ensayar solo el desplazamiento.
- **Guardado funcional de Isla.** Se conserva el formato de `@FLAGS`. El bloque opcional [`@FLIES`](../../game/partida.hpp) conserva la fase, tramo, velocidad, contador, espera y brillo. Se reconstruyen los restos del desplazamiento sin hacer sorteos. Se comprueban 150 pasos, cuatro reinicios intermedios, pantalla y estado tras la recarga, dos luces ocultas con su espera a cero y el rechazo de bloques dañados. Una partida antigua sin bloque reconstruye las luces con la semilla de la sala y conserva el azar de la partida. Se prueba el guardado inmediato idéntico y su migración después de avanzar. Estas partidas antiguas carecían de la fase exacta de cada insecto.
- **Límite.** El contraste nativo parte de los registros reales al cargar cada sala. No afirma que todo el historial previo coincida entre los dos motores. Desde el mapa se miden 12 sorteos al iniciar ambas luces. Al entrar mediante un objeto de otra sala del bosque se ve además SC 156 en la ranura 2 tras cargar desde la ranura 1. La [sonda de Isla](../../tests/isla.cpp) reproduce ese orden por separado. Estas medidas verifican fases y coordenadas, sin comparar los colores de cada píxel del traje.

### Reproducción del contraste de azar

Con `tests/isla.cpp` compilado, el primer comando contrasta las firmas conservadas sin la copia original. El segundo requiere las instantáneas de la máquina de las [partidas VGA](../partida_vga.py) y escribe resultados nuevos en `build/`.

```text
python -B -X utf8 research/recorrido_vga_azar.py build/isla.exe --repetir research/recorrido_vga_azar.json
python -B -X utf8 research/recorrido_vga_azar.py build/isla.exe --mapas build/partidas/inicio build/partidas/base-tripulacion build/partidas/H-CMO-continua-f build/partidas/T-MCO-recargas-e build/partidas/T-COM-continua-c build/partidas/H-OCM-continua-e --tesoro build/partidas/H-CMO-continua-f
```

### Orden de la salida de LF 58

**Corregido.** En el paso de 218 a 215 el protagonista llega a (152,78) en el cuadro 208230. SC 2 sigue en la ranura 1 en 02DE. El cambio de sala empieza en 208239 y conserva todavía los registros (4037028768,2431810203). Al terminar las dos inicializaciones se observan 12 avances y en 208248 aparece el decimotercero con Var[100] = 232. De 215 a 220 se midieron la llegada a (−20,110) en 209330, el cambio en 209339 y Var[100] = 27 en 209349. [La marcha](../../game/rooms/costa.hpp) espera al inicio del ciclo siguiente antes de ejecutar la salida. Primero se cargan las luces y después avanza SC 156, sin actualizar las luces antiguas ni adelantar las nuevas. [La prueba integrada](../../tests/isla.cpp) usa las tres fases posibles del clic de 218 a 215 y comprueba 180 reanudaciones por fase.

## R87. Viajeros y saludo en la sala 49

**Comparación directa.** La [sonda de viajeros](../recorrido_vga_viajeros.py) toma [ocho trayectos](../recorrido_vga_viajeros.json) de 218 a 85 hasta que un viajero se acerca al protagonista y empieza la conversación en 49. Cinco tienen un viajero y tres tienen tres. En cada entrada el motor recibe los registros previos a EN, la posición de llegada, las orientaciones anteriores y el último rival. Se comparan simultáneamente posición, orientación, destino o espera y los registros de azar. Las observaciones de la copia se consumen por orden y no se reutilizan entre ciclos.

- **Corregido.** [LS 202](../../game/rooms/camino.hpp) proyecta el inicio del trayecto, avanza con velocidad (1,1) y resuelve el giro antes de ocultar al viajero. Un inicio demasiado cercano al protagonista puede dejar visible al actor en espera de otro sorteo. Coinciden los 604 ciclos, con 1.120 estados individuales. Se observaron 43 esperas fuera de sala y un reintento visible.
- **Corregido.** Los seis valores de Var[359] entre 2 y 7 aparecen en la muestra. LS 200 cede en 0000 antes de elegir el saludo en 000C. Entre ambos se ejecuta SC 156. Los ocho rivales, los registros al entrar y las frases con sus registros coinciden. El texto se identificó entre 39 y 85 cuadros después de entrar, incluida la carga. Se vieron tres de los cuatro saludos. En seis casos el sorteo inmediato daba otro saludo.
- **Guardado funcional de Isla.** La [regresión](../../tests/isla.cpp) guarda y restaura cuatro secuencias de marcha, incluida la reaparición de un viajero demasiado cerca de (71,86). El [lector](../../game/viajeros.hpp) reconstruye el tramo desde su origen, orientación, destino y tiempo transcurrido. Usa los bloques opcionales `/W` y `/F`. Una partida antigua con `/R` puede continuar hasta que se asigne otro recorrido. Se rechazan tramos inválidos. La [prueba web](../../tests/camino.py) espera al saludo y comprueba las respuestas, el desplazamiento del menú y la retirada.
- **Comprobación funcional.** Se completaron los seis órdenes de incorporación por ambos finales en [el recorrido de Isla](../../tests/recorrido.cpp), con recargas y sin ellas. Los 24 recorridos validaron 18.284 puntos de guardado. No se modificaron las rutas para obtener estos resultados.
- **Limitación.** Las ocho capturas comienzan en 218. No se ha establecido la sincronía de todos los sorteos previos, ni figuran todos los colores, nombres ni los píxeles de los viajeros en esta comparación. El control de 35 ciclos en [el ensayo de ranuras](../reloj_guiones.md#comparación-de-los-duelos-con-viajeros-y-carla) sigue dependiendo de liberar artificialmente una ranura durante un ataque.

```text
python -B -X utf8 research/recorrido_vga_viajeros.py build/isla.exe --repetir research/recorrido_vga_viajeros.json
python -B -X utf8 research/recorrido_vga_viajeros.py build/isla.exe --inicio build/partidas/inicio --tesoro build/partidas/H-CMO-continua-f build/partidas/H-OCM-continua-e build/partidas/H-MCO-recargas build/partidas/T-COM-continua-c build/partidas/T-MCO-recargas-e build/partidas/T-OMC-recargas-b build/partidas/T-MOC-continua-b
```

## R91. Lección y anuncio de la máquina

**Comparación directa.** La [sonda](../recorrido_vga_gimnasio.py) parte de `compras.estado`, completa el entrenamiento por teclado y ratón y comprueba la vuelta al mapa 85 con el indicador 19 y las respuestas 2 y 8. En los [datos de la sesión](../recorrido_vga_gimnasio.json), la ranura 2 de SC 156 pasa de 2 a 130 durante la llamada y de nuevo al apartarse. Sigue activa durante el primer plano en 76 y la clase en 60. Las filas de `sc156` contienen cuadro, sala, ranura, estado y desplazamiento decimal de SC 57.

**Corregido.** En otra ejecución desde SC 57 en 1307 se mide el anuncio antes de la entrada de la máquina. La marca del efecto 50 dura 3.467,146 ms. En 131E se borran la marca y el mensaje. El maestro parte de X 210, abandona la pantalla por X 400 y entra la máquina hasta X 194 en 137E. [Isla](../../game/rooms/gimnasio.hpp) esperaba 150 pasos cuando no había salida de sonido, frente a los 104 que dura la mezcla a 44.100 Hz. La [regresión en pueblo](../../tests/pueblo.cpp) compara la misma secuencia sin dispositivo y con 1.470 muestras por paso. En ambos casos avanza a la pausa al cabo de 104 pasos, unos 3.467 ms.

**Limitación de audio.** El [comparador](../auditoria_sonido_vga.py) mide la mezcla de la partida frente al efecto reproducido de forma aislada en el motor. En el primer segundo, el pico de las ventanas de 1/300 s es −12,715 y −12,834 dB, el nivel eficaz −16,133 y −15,645 dB, respectivamente. Con el umbral 0,0003, la última ventana audible acaba en 3.463,333 y 3.440 ms. Es una toma y no acredita que coincida cada muestra. Las liberaciones de recursos de EX 43 y EX 60 y los controles adicionales de Isla conservan el [límite previo](cierre-duelos.md#r91).

```text
python -B -X utf8 research/recorrido_vga_gimnasio.py build/auditoria_sonido.exe build/partidas/H-CMO-continua-f
```

## R117. Veinte salas del bosque

La [comparación de LF 58](bosque-vga.md) detalla por sala las capas, los verbos, los caminos, los retornos y las pruebas de imagen a seis bits.

## R91. Las dos preguntas de la máquina

**Corregido y comparado.** El [registro de las dos preguntas](../recorrido_vga_preguntas.json) recoge el estado, las capas visibles por traje y las huellas de las tres imágenes. En cada pregunta se encontraron 1.219 píxeles diferentes dentro del rectángulo (115,68)–(229,124). Tras conservar las capas del último golpe y de la parada, las dos vistas completas de la sala coinciden en sus 46.080 píxeles.

Para repetirlo, desde la partida VGA tras las compras, pasar el peaje con el arenque, entrar por 593 al gimnasio, pulsar el botón derecho en (135,73) y elegir seis veces la primera línea en la puerta. Al terminar el último golpe, esperar la primera pregunta, retirar el cursor al panel (90,180) y tomar la vista. Elegir la respuesta 2 y repetir en la segunda pregunta. En ambos casos se lee sala 60, posición (134,123), orientación 0, cámara 0 y saldo 173. Las dos vistas se tomaron de nuevo a partir de la partida H-CMO continua en los cuadros VGA 124002 y 126564.

Para las capas, leer las apariciones de los actores 1 y 3 en la tabla DS 6910h con paso de 130 bytes y consultar su trazado con [capas_marcha.py](../capas_marcha.py). Quedan cuatro capas activas en el traje 44 y nueve en el 107. La acción 16 llega al séptimo cuadro. La 15 termina de mover dos capas durante la primera frase. Las acciones 4 y 5 de la boca conservan las demás.

Las huellas SHA-256 usan las primeras 144 filas en orden de barrido. Cada píxel ocupa cuatro bytes little endian con valor `(R6 << 12) | (G6 << 6) | B6`, donde cada canal RGB de ocho bits se desplaza dos posiciones a la derecha. Para verificarlo en el motor, ejecutar [tests/pueblo.cpp](../../tests/pueblo.cpp). La prueba `checkLastPose` evalúa las dos vistas con FNV-1a de 64 bits, una operación por píxel con el mismo valor, y exige `15067056881176781286`. El panel de opciones y el tiempo de espera del jugador quedan fuera de esta medida.

## Puente, gimnasio y tesoro

La [sonda](../recorrido_vga_pasajes.py) compara el [motor](../recorrido_vga_pasajes.cpp) con la partida local. Pasaron 172 comprobaciones, entre ellas 143 órdenes, 20 vistas y seis ciclos. Se corrigieron la entrada 593 del gimnasio (D138), la selección del segundo objeto sobre la X y los rechazos (D139), la máscara del guardián (D141) y el ritmo del puro (D142). Véanse las [regresiones](../../tests/pueblo.cpp) y los [datos de referencia](../recorrido_vga_pasajes.json).

El primer comando vuelve a medir la copia local. El segundo contrasta el ejecutable con las medidas guardadas.

```text
python -B -X utf8 research/recorrido_vga_pasajes.py build/ps47.exe --partida build/partidas/H-CMO-continua-f --salida build/pasajes47.json
python -B -X utf8 research/recorrido_vga_pasajes.py build/ps47.exe --repetir research/recorrido_vga_pasajes.json
```
