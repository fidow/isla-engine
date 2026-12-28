# Taberna, cocina y composición de escenas

Los números remiten al [plan de partida](https://github.com/fidow/isla-engine/blob/3fa9686/ROADMAP.md#L33). «Copia» designa los discos y las rutinas originales ejecutadas en memoria. «Motor» identifica ensayos con los binarios propios. Los resultados de dibujo corresponden a VGA. El arte HD tiene trazos y proporciones propios.

## R33

**Coincide en la copia.** Los [puertos VGA](../dac-vga.md) devuelven los valores de las 83 paletas. Se contrastaron [111 vistas de 81 fondos](mirador.md#33--fondos-color-e-iluminación), el encendido y el apagado de luces y los cambios de paleta al entrar. El [cable](../postes.md#reloj-de-la-sala-48) tiene su propia medida de tiempo. El control de inicio de la sala 90 está retirado.

**Limitación.** Las lecturas de puerto fijan las componentes digitales. El monitor, la gamma y el retrazado dependen de la tarjeta y la pantalla físicas. La variante 4 se ensaya donde hay una rama de diagnóstico. El editor de salas y otros modos de presentación están fuera del inventario de juego.

## R43

**Corregido y probado.** En los [retratos](taberna.md#r43-y-r85-salas-79-81-y-82), el [contraste de cinco vistas](../retratos.md) detectó 82 píxeles de los ojos de Mancomb perdidos al cambiar de estado. Se mantienen también al volver al menú. Se midieron en la copia tres ciclos de entrada, tres de parpadeo para Mancomb y cuatro para Esteban y el vendedor. Al retirar primero 849 se añade un ciclo. [Prueba del motor](../../tests/taberna.cpp) y [prueba en el navegador](../../tests/retratos.py).

**Limitación.** [Activaciones](../activaciones_retratos.py) sigue las llamadas anidadas desde la entrada de los retratos. Entre 15 rutas de Esteban no aparece una activación de 897. Los tres controles con 897 inyectado demuestran que se retira. En 71 rutas del vendedor no se inicia LS 201. Forzarlo da 21 dibujos alternos. Los ensayos preparan los momentos de la opción y el fin del mensaje. Un recorrido finito de entradas no descarta otro origen indirecto. Se conservan las ramas de diagnóstico sin añadir un disparador al juego.

## R59

**Corregido y probado.** La [copia](../taberna_dos.py) proyecta (595,125) en (593,127) con la zona 10 cerrada. Desde (550,120) se llega en seis ciclos. LS 218 abre el paso, apunta a (660,120) y termina en (638,116) seis ciclos después. La [regresión de puerta y marcha](../../tests/taberna.cpp) comprueba las posiciones y la retirada del permiso al salir. [Máscara y avisos](../cortina.md).

**Coincide en estados preparados.** Los [seis recortes de cocina](planos.md#recortes-del-motor-frente-a-la-referencia) comprenden 1.024 píxeles RGB antes y después de coger la carne, la cacerola y el pescado. El fondo contiene la cacerola bajo la mesa en (104,112). El objeto 333 pinta el hueco de 16 × 8 al retirarla, con 102 píxeles distintos. Se verifica la restitución de los tres objetos. [Copia y motor](../objetos_dos.py) y [estados de prueba](../../tests/escenas.cpp).

## R85

**Corregido y probado.** [SC 90 y LS 202](../ordenes_dos.py) sitúan el anuncio en el paso 24 de la segunda frase y alternan cada 18 pasos. Se cubren Esc antes y después de la activación, la oferta ordinaria y los 14 saltos de anulación. La [prueba nativa](../../tests/taberna.cpp) recorre 402 estados de menú y 67 opciones. [Chromium](../../tests/publicidad.py) verifica el rótulo, los clics y el regreso. Las [voces](../voces_taberna.py) suman 185 mensajes y 229.810 píxeles.

**Limitación.** Se ejecuta la rutina de Esc en puntos definidos de SC 89 y SC 90. Los tiempos de pulsación física entre dos caracteres no se pueden reconstruir de la tabla de saltos. El contraste de paleta se limita a la salida VGA elegida y las [variantes observadas](../publicidad.md). El proyecto retiró EGA.

## R145

**Corregido y probado.** [Las dos ranuras de salida](taberna.md#r59-y-r145-sala-28-y-entrada-en-la-cocina) confirman que los temporizadores se solapan. Con 1.800 unidades ordinarias vence primero LS 212 en el ciclo 102. Con 60 vence LS 211 en el 11. Las 725 mediciones de distancia dan 261 desvíos por distancia estrictamente menor de cinco. En 29 recorridos coinciden 3.436 posiciones y orientaciones. LS 220 deja caminar al cocinero y bloquea la vuelta si al llegar continúa el diálogo. [Prueba de servicios, avisos y recargas](../../tests/taberna.cpp). Las [diez rutas del relato](../reloj_cocinero.py) con tres velocidades suman 7.348 ciclos y 2.081 muestras de traje.

**Coincide el giro en la copia.** [LS 206](../reloj_comensales.py) calcula los objetos de la lámpara y del pirata 335–340 y de la cadena 370–372. En 13 ciclos se registran 26 órdenes. El par 335/370 se repite al inicio de cada vuelta. La sonda omite la escritura en la página VGA, lee los dos recortes de OI y la paleta PA de los discos y los compara con el RGB emitido por [la sala del motor](../../tests/taberna.cpp). Los 37 pasos, dos vueltas y el comienzo de la siguiente, coinciden en 120.768 píxeles, incluida la unión de ambas regiones. Cada vista dura tres pasos a 30 Hz. La vuelta ocupa 0,6 s de juego.

**Corregido y probado.** Con los registros A943DE35 y 37A9ED27, LS 210 elige 341 en el ciclo 112 y 359 en el 117. En este último ciclo el original da **dos** órdenes. Inicia el gesto nuevo y restituye 341. El motor omitía el regreso y dejaba una manga a mitad del gesto. [El reloj de las mesas](../../game/rooms/pueblo.hpp) ahora completa el gesto anterior antes de arrancar otro. La sonda suministra la clase del directorio 0O y el estado de cada imagen. La copia abre las ranuras y calcula los sorteos, las esperas y los números de imagen. Se cotejan las nueve posturas en cada ciclo junto al pirata 368/369.

| Ensayo de 3.300 ciclos | Fin de LS 207 | Sorteos de mesa y demora | Ciclos con dos órdenes |
|---|---:|---:|---:|
| Cámara fija | 3.200 | 537 | 91 |
| Movimiento en 0–3 y 10–48 | 3.217 | 530 | 88 |

**Corregido y probado en el motor.** Al cargar se perdían el giro, el fuego, las nueve posturas y las esperas. El bloque opcional `@BAR28` de [la partida](../../game/partida.hpp) preserva la fase, incluidos los pasos entre dos ciclos. Se compara la pantalla al recuperar cada uno de los 37 estados y tras otros 36 pasos frente a la ejecución continua. Se ensayan también la lectura del formato anterior y el rechazo de valores corruptos. El formato de guardado es propio. Esta prueba no lee partidas de la copia.

**Limitación.** Las entradas de cámara y los registros de azar se fijan en la sonda. No se conoce la fase acumulada de la música, el fuego y las órdenes del jugador al entrar desde una partida libre. La [comparación del generador](cierre-general.md#r23) mide esa cuestión por separado.

## R171

**Coincide en la copia.** [Máscaras, objetos y orden de dibujo](planos.md) cubre los 63 planos de fondo y 598 de objeto. La rutina lee 5.051.840 bits, incluidos los 80 antes inferidos en 356, 357, 358, 377 y 842. El ensayo conserva la sala entera alrededor de cada bloque. Coinciden 3.052 celdas de 120 trajes, 184 con desplazamiento de la siguiente capa, y 6.491 ordenaciones con 40.509 posiciones. El contraste de 2.883 composiciones incluye 80 fondos, 568 objetos y 2.235 pares con intersección. Se cotejan 134.622.720 índices y 16.567.360 bytes de máscaras.

**Corregido y probado.** En el [cruce en la taberna](taberna.md#r59-y-r145-sala-28-y-entrada-en-la-cocina) Guybrush queda detrás a Y 110 y delante a 140. Los pies a igual altura se resuelven por número de actor. Las seis comparaciones con los jefes y el cocinero sentado dan 276.480 píxeles RGB coincidentes. En los empates se fuerza la posición para aislar el orden. [Las 23 imágenes sin vínculo inicial](sueltos.md) se revisaron individualmente. Se recuperaron 91 y 904 en el camarote y 759 al recoger la llave del barco fantasma. [Otros cruces corregidos](cierre-pueblo.md#r153).

**Limitación.** El ensayo de dibujo prepara las combinaciones, incluidas algunas incompatibles durante el juego. La ficha de imágenes sin vínculo distingue las que se borran al recogerlas de las que carecen de un disparador observado. Ninguna ausencia en una búsqueda literal demuestra por sí sola que una escritura indirecta sea imposible.

## R200

**Corregido y probado.** [La cocina](cocina.md) cubre 2.935 muestras de desgaste y trasvase de grog, 52 composiciones del vertido y [784 muestras de la gaviota](../vuelo_gaviota.py). El vertido tarda 33 pasos y las esperas de LS 201 duran de 3 a 15 pasos según la entrada. [Pruebas de guardado](../../tests/grog.cpp) y [vuelo en navegador](../../tests/gaviota.py). El [relato del cocinero](../cocinero.md) y el giro de la lámpara se tratan en R145. El [jarrón](../jarron.md), las [entregas](cierre-comercio.md#r39) y el [pétalo en la carpa](cierre-duelos.md#r103) tienen pruebas independientes.

## Reproducción

Los contrastes con la copia necesitan los discos, los listados y las dependencias descritas en [investigación](../README.md). Con los binarios de la misma revisión se pueden repetir estas medidas y las de [planos](planos.md#reproducción).

```powershell
$bin = 'build/isla-windows-x64/Release'
python -B research/comensales.py
python -B research/reloj_comensales.py "$bin/prueba_taberna.exe"
python -B research/taberna_dos.py "$bin/prueba_taberna.exe"
python -B research/voces_taberna.py "$bin/prueba_taberna.exe"
python -B research/reloj_cocinero.py "$bin/prueba_costa.exe"
python -B research/activaciones_retratos.py
python -B research/ordenes_dos.py
python -B research/cocina_dos.py "$bin/prueba_grog.exe" "$bin/prueba_pueblo.exe"
python -B research/vuelo_gaviota.py "$bin/prueba_pueblo.exe"
```
