# Isla Mono en tierra firme

Los números de línea corresponden al [ROADMAP anterior a esta revisión](../../ROADMAP.md). Los tiempos están en pasos de 30 Hz, con la velocidad de texto normal y sin saltar páginas salvo indicación expresa. Hay tres tipos de evidencia.

* **DOS** indica una rutina ejecutada sobre la copia local en `MONKEY`. Al concatenar dos rutinas se especifica el punto de unión. No se presupone que una ejecución aislada reproduzca una partida entera.
* **Recursos** indica lectura de bytes, imágenes, listados o tablas de esa edición. Permite demostrar una orden, un valor o un plano. La duración real de una orden que depende de otros guiones exige otra medición.
* **Motor** identifica pruebas de C++ o de la compilación web. Los clics, el guardado y la restauración comprueban consecuencias jugables. Por sí solos no demuestran coincidencia con DOS.

## Cómo repetirlo

Se necesitan los discos y el ejecutable de investigación, los listados locales en `src/salas`, Python con Unicorn y Pillow y un compilador C++20. Ejemplo en la consola de herramientas de Visual Studio, desde la raíz. Los binarios de prueba no enlazan SDL. El juego distribuido no requiere estos materiales de investigación.

```bat
if not exist build\isla mkdir build\isla
python -B tools\recursos.py build\isla\recursos.hpp
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /Od /I. /Ibuild\isla research\reloj_isla.cpp /Fobuild\isla\reloj.obj /Febuild\isla\reloj.exe /link /STACK:33554432
python -B research\reloj_isla.py build\isla\reloj.exe
python -B research\marcha_isla.py build\isla\reloj.exe
python -B research\puntero_isla.py build\isla\reloj.exe
python -B research\lanzamiento_isla.py build\isla\reloj.exe
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /Od /I. /Ibuild\isla tests\isla.cpp /Fobuild\isla\isla.obj /Febuild\isla\isla.exe /link /STACK:33554432
build\isla\isla.exe
for %s in (viajes azar_isla alimentar trepa gestos_aldea) do python -B research\%s.py build\isla\isla.exe
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /Od /I. /Ibuild\isla tests\debug.cpp /Fobuild\isla\debug.obj /Febuild\isla\debug.exe /link /STACK:33554432
build\isla\debug.exe
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /Od /I. /Ibuild\isla research\cumbre.cpp /Fobuild\isla\cumbre.obj /Febuild\isla\cumbre.exe /link /STACK:33554432
build\isla\cumbre.exe > build\isla\cumbre.csv
python -B research\cumbre.py build\isla\cumbre.csv
for %s in (buitres herman grieta chozas optica catalejo oreja santuario aves platanos dac_vga verificar-favor) do python -B research\%s.py
```

[El cronómetro](../reloj_isla.py) verifica el código de cada orden antes de pasarla al planificador 649C–64D7. La ranura local recibe el fragmento original y la rutina 03E8–0423 descuenta el tiempo. Se detiene en 6526, antes de ejecutar la primera orden posterior. Con el reloj a 6 unidades, una cesión dura tres pasos. Una espera de 60 se reanuda tras 33 pasos y una de 120 tras 63. SC 44 cambia el reloj a 12 en el plano general. El programa sin argumentos imprime **124 intervalos** por grupo. Con la [sonda C++](../reloj_isla.cpp) compara **1.202 muestras** entre cambios de estado, posiciones, páginas y distancias. Algunas muestras comparan límites de fase y otras un ciclo completo. El conteo por grupo se imprime al final.

Los 16 ensayos de navegador usan Playwright con Chromium y una compilación web de depuración servida en el puerto local 8138. Se repitieron con éxito antes del último ajuste de entrada de Herman, el guardado del reloj de la puerta, el acceso al fuerte por proximidad y el segundo memo, que se verificaron en las pruebas nativas. Desde la raíz se pueden repetir en la consola de herramientas de Visual Studio.

```bat
for %s in (cumbre herman herman_fuerte herman_playa herman_plaza platanos explanada llave aldea chozas favor presa charca catalejo aves seguimiento) do python -B tests\%s.py
```

## Mono y marcha

**Línea 23. Corregido y probado.** [Acercamiento y giros](../marcha_isla.py) ejecuta la rutina de aproximación al actor de DOS y la marcha con sus giros. La separación del claro es 36, suma de los anchos 24 y 12. Se probaron los dos lados y las cuatro orientaciones iniciales de cada personaje. Las 379 muestras incluyen la marcha del mono de (214,106) a (73,103). Se corrigieron la separación, el giro, la marcha hacia el árbol y el paso libre del claro en [GroveVisit](../../game/cinematics/mono.hpp). El bloque opcional `APEWALK` conserva la trayectoria al cargar a medio camino. [Pruebas nativas](../../tests/isla.cpp) cubren guardar, cargar y rechazar un bloque incoherente.

**Línea 23. Coincidente en las condiciones medidas.** [Alimentación](../alimentar.py) da 184 muestras para los cinco plátanos y el rechazo de la brújula. [Trepa](../trepa.py) da 32 ciclos y comprueba el regreso al traje 6. [Azar](../azar_isla.py) comprueba 31 esperas y 198 secuencias de claro y saludos. [Gestos](../gestos_aldea.py) compara 1.200 ciclos de LS 215, con el actor, la pose, la espera y ambos registros. Las aves comparten ahora los sorteos de la isla. El contraste intercalado se detalla en la línea 99.

**Límite.** La sonda de alimentación se detiene al imprimirse el rechazo. No mide la cara posterior del mono. La [prueba de seguimiento](../../tests/seguimiento.py) cubre el regreso después de entregar una sola pieza. No mide la prioridad simultánea de SC 43 y LS 202 al volver a la sala 2. El mapa diminuto usa su propia rejilla y el seguimiento por distancia no reconstruye cada entrada con los mismos desvíos del original. Los trajes 6 y 74 se comprueban por pose y altura. La sonda no decodifica todas sus capas en la misma superficie de vídeo que el juego original. Se han probado la compañía del mono, la permanencia al guardar y la resolución de la explanada, sin una traza completa que combine peatones, guiones de ambiente y todos los sorteos de una partida.

**Ritmo de aldea y plaza. Corregido y probado.** El paso libre de [Atlas](../../game/rooms/archipielago.hpp) usa la rutina de marcha de las salas y conserva el progreso al cambiar de destino. Las 88 muestras frente a DOS incluyen (506,133) a (350,136) en 60 pasos y (224,136) hacia (650,118), proyectado en (650,121), en 198. [Viajes](../viajes.py) coteja además 190 muestras de cuatro entradas y tres anfitriones. La llegada ante la nariz admite la proyección (676,111) y la de partidas antiguas.

## Poblado

**Líneas 55 y 195. Corregido y probado.** [SC 99 y LS 202](../reloj_isla.py) leen los textos de los discos, ejecutan en DOS el ajuste de líneas A353–A36E y A422–A4F2 y leen el contador 5978. Los nueve turnos de entrada duran 135, 147, 57, 45, 114, 63, 84, 117 y 93 pasos. Hay seis pasos de silencio antes del noveno. Se corrigieron los cortes en las páginas 1, 2, 5 y 8. La fuente de la adaptación omite el símbolo 0F tras el nombre de la isla. La medición lo incluye.

Las ocho páginas de la fuga durarían 75, 84, 57, 66, 93, 156, 153 y 69 pasos. La nueva [fuga](../../game/cinematics/aldea.hpp) sigue los seis destinos de SC 99 con velocidades (8,2) y escalas 38 y 75. Se han comparado 225 ciclos de posición, dirección, escala, cámara y páginas restantes. La reconstrucción parte de (299,102), inicia el barrido en el paso 117 y llega al desplazamiento 264 en el 216. La salida al norte en el 675 corta **la sexta página tras 84 de sus 156 pasos**. Es la réplica en la que los caníbales recuerdan que también deben vigilar su colesterol. Las dos últimas no llegan a mostrarse.

**Límite de la fuga.** Los movimientos, las esperas y el texto se midieron por separado. El barrido se reconstruye sumando ocho píxeles por ciclo hasta el centro 424. Falta una captura continua de los dos primeros planos, los fundidos y ese barrido junto a las voces de los anfitriones. La sexta página es el resultado reproducible de componer las órdenes sin avance manual. La ruta de devolución y el inventario se comprueban en [chozas](../chozas.py) y [depuración](../../tests/debug.cpp).

**Línea 75. Corregido y probado.** En el arranque 08D8 de DOS los anfitriones miran al frente y 98B0 conserva la orientación al reinicializar. Se contrastan 60 muestras de marcha y giro al recibir al visitante. La primera intervención llega en el paso 66 mientras Guybrush sigue andando. Después de la promesa LS 213 espera 18 pasos y la nueva conversación LS 216 espera seis antes de reanudar los gestos. Se probaron ambos reinicios y el plazo de 603 pasos de LS 204. No se ha reproducido la orientación que deja cada uso anterior de esos mismos actores en otras salas. Para el vecino de LS 207 se midieron 63, 123 y 87 pasos. Solo entra por ramas concretas de LS 202 y SC 103 y no se dispone de una partida idéntica donde observar su concurrencia.

**Línea 183. Corregido y probado.** [Puertas y chozas](../chozas.py) distingue las cinco marcas de visita y la choza elevada. La puerta reforzada comienza con 964, pasa a 965 en el paso 33 y vuelve a 964 en el 66. Se comparan 67 estados con las dos pausas de LS 212. El guardado opcional `DOORCLOCK` se prueba en 65, al volver a cero y al cargar una partida anterior sin ese campo. El gesto 246 orienta a Guybrush al frente para la segunda réplica de 963. Es una lectura de la orden y una prueba de pose en el motor. El fotograma facial exacto no se midió en DOS. La ofrenda de LS 205 y las descripciones de Herman varían según la visita. Las pruebas de objeto, propietario y diálogo cubren las ramas accesibles. Se omiten las operaciones de gestión de memoria y no se observó en DOS cada interrupción de primer plano.

**Línea 185. Corregido y probado.** [Favor](../verificar-favor.py) comprueba las condiciones de regreso, las dos preguntas, 21 páginas de la entrega, la pista y los tres destinos de salto. En [la entrega](../../game/cinematics/entrega.hpp) el alzado empieza con tres pasos y la siguiente pose dura doce. La vuelta dura nueve. La retirada escalona a los tres actores con dos separaciones de seis pasos. Se cotejan 156 muestras de dos marchas de retirada de cada actor y otras 99 de SC 101 con centro de cámara 400, avanzando los mensajes sin demoras. Se conservan las paradas al pasar a 130 y 175 píxeles a la izquierda del centro. El [primer plano y el hundimiento](finales.md) tienen pruebas específicas. Los fundidos no tienen medición de luminancia sincronizada con el cambio de sala. El guion ordena la transición, pero el cronómetro aislado no observa el controlador de vídeo al cargar otro fondo.

## Santuario y cabeza

**Líneas 77 y 79. Corregido y probado.** [Santuario](../santuario.py) comprueba los 15 objetos y los nueve ídolos. La pose 11 de SC 2 dura 12 pasos en los nueve. En LS 205 la espera inicial de 33 se solapa con la marcha. Después de la llegada hay dos cesiones y las fases de respuesta duran 18, 12 y 27 pasos. El objeto 148 permanece mientras el mono se sujeta y la reapertura usa 145 a 147 cada tres pasos. [Explanada](../../game/puzzles/explanada.hpp) y [pruebas](../../tests/debug.cpp) cubren soltar la nariz con y sin acompañante.

[SC 91](../oreja.py) verifica las siete imágenes y máscaras de 150 a 156. Las poses 6 a 11 empiezan en 0, 78, 96, 117, 180 y 192. En el paso 225 se vuelve de la sala 69 a la 12. De 243 a 258 aparecen las seis imágenes con separación de tres pasos. El control vuelve en 261. Se comparan 87 ciclos. El [ensayo web](../../tests/llave.py) incluye guardar, cargar, entrar y probar el cierre de depuración.

**Límite de LS 201.** [Búsqueda de invocaciones](../oreja.md#alcance-comprobado) no encuentra una orden directa de cierre en sala 12. Las cuatro llamadas globales literales operan en otras salas. Un número de guion calculado en ejecución no se puede descartar con esa búsqueda. El cierre sigue reservado a depuración. Tampoco se confunde la máscara del objeto 150 con un cambio de fondo. Sus colores son idénticos y difieren seis píxeles de máscara.

## Grieta, presa y óptica

**Línea 61. Corregido y probado.** [Grieta](../grieta.py) verifica el bit 562 y el diálogo inicial del modo 4. Se midieron los dos amarres de LS 202, 69 y 51 pasos. Las cuatro ramas de LS 201 y las cuatro de LS 203 coinciden en 15, 54 y 21 para bajar y 15, 51 y 21 para subir. Se corrigió el tiempo de cada fase y el avance del traje en [la escalada](../../game/puzzles/grieta.hpp).

**Líneas 61 y 99. Limitación medida de color.** [DAC VGA](../dac_vga.py) intercepta las escrituras originales a 3C8 y 3C9. En 83 paletas, 21.248 entradas y 188 sustituciones, el canal enviado al puerto es el de ocho bits desplazado dos posiciones. Los recursos de la adaptación conservan la paleta fuente. Si los seis bits se expandiesen linealmente a 255, cambiarían 80 de 81 índices usados en el fondo 18, 45.870 de 46.080 píxeles. En el fondo 15 serían 139 de 145 y 68.545 de 69.120. La diferencia máxima es tres unidades por canal. No se ha aplicado una transformación global a todos los colores a partir de esa hipótesis. No hay captura de la salida analógica del monitor ni de la secuencia completa de escrituras durante el fundido. La sustitución 3 por 15 en la ola del modo 4 se comprueba por la orden del guion.

**Línea 97. Corregido y probado.** Para OC 163 y LS 200 se ejecutó 7112–7136 de DOS con el punto de uso (255,136) y 289 posiciones próximas. Se admiten las 121 con máximo de las dos diferencias absolutas menor o igual a cinco. Se comparan con [RiverState](../../game/puzzles/charca.hpp). La piedra cambia de pose en tramos de 6, 3 y 6 pasos. La explosión dura 30, el torrente 18 y el plano general 216. Se incorporan Guybrush y la siguiente ola a los 96 y 186 pasos del plano general. El agua avanza cada tres pasos. Las órdenes de sonidos 32 y 42 se localizan en SC 44, 0040 y 0042. El corte de 32 está en 00EC. Las pruebas de fase y de la pólvora no miden la mezcla ni la latencia acústica de los dos efectos.

**Línea 99. Corregido y probado.** [Óptica](../optica.py) y [catalejo](../catalejo.py) comprueban tres salas y siete vistas. Se midieron los intervalos de SC 154. El alzado dura 69, el cambio de inclinación 33, el nivel 15 y la bajada 33. Al girar el mecanismo cambia el dibujo en el paso 6 y acaba en el 9. Cada tramo de escalera dura nueve pasos. La lente espera seis y mantiene el foco 39. La cima usa escala 140. Las acciones 10 y 11 de esa variante no aparecen como tales en el traje 100, así que se reutilizan las fases de alzar y nivelar. Falta una imagen original del actor durante esas órdenes para decidir qué celdas conserva.

## Aves, mapa y estela

**Línea 99. Corregido y probado.** [Marcha de las aves](../marcha_isla.py) ejecuta SC 45 con una ranura por actor y una pareja de registros de azar. Hay 241 ciclos por ave en las salas 20, 11, 15, 80, 130, 131 y 132, en total 3.374 muestras. Incluyen posición, orientación, objetivo y ambos registros. Se intercala una tirada del claro de la sala 21 antes de 130. Se corrigió el paso fraccionario diagonal y la espera hasta el siguiente ciclo en [SeaBirds](../../game/cinematics/cumbre.hpp). La extensión `WINGS` conserva la fase al cargar. La cámara recibe dos centros prefijados. Estos ensayos no fijan el orden de todos los guiones ajenos a SC 45 en un recorrido libre.

**Línea 101. Corregido y probado.** La estela de SC 36 emite una marca cada nueve pasos y SC 35 la conserva 24. [Puntero](../puntero_isla.py) ejecuta el marcado de columnas D80A y DAA6 y la selección 4924. Se cotejan 59.904 puntos en los trajes 3, 4, 73, 5 y 17 con ocho alineaciones horizontales, incluyendo píxeles transparentes. La selección respeta columnas de ocho píxeles y los extremos verticales. La ordenación B83E devuelve (3,4), (1,3,4) y (1,2,3,4) con las aves a la misma altura lógica 200. La elevación gráfica no cambia ese orden.

[Buitres](../buitres.py) coteja 128 coordenadas, las dos variantes y la secuencia de ala 1,2,3,4,5,5,4,3,2,1. El primer plazo es 303. El regreso empieza en 276 y 309 desde el vuelo, las espirales en 357 y 390 y se estabilizan en 510 y 543. Se aplican 51 cambios de escala de 255 a 5 y se recupera 255 en el siguiente estado. Se conserva el lector de guardados anteriores a `VULTURES2`. Se midieron la ordenación, las cesiones y los valores de escala. No se reconstruyó el recorte de cada píxel escalado durante el solapamiento de ambos trajes.

## Herman, cumbre y desenlace del lanzamiento

**Línea 127. Corregido y probado.** En la sala 3, EN 011E activa LS 200 a pie en las zonas 0 a 18. El motor permite ahora acceder al fuerte por proximidad sin señalar el objeto. De las 81 distancias comparadas con 7112–7136, 25 admiten la entrada a dos píxeles o menos de (119,57). En [el fuerte](../../game/rooms/archipielago.hpp) se prueba empujar el cañón 844 y tomar el catalejo 843 en ambos órdenes, sin conceder la visita. El cañón tarda 45 pasos en dejar visibles 846 y 848. Al coger pólvora se adquiere 845 tras seis y la pose termina tres pasos después. [Herman](../herman.py) coteja 108 grupos, 145 páginas y once separadores de SC 92, además de cinco grupos y ocho páginas del fuerte. Las esperas del fuerte, tierra, playa y permanencia son 33, 63, 93 y 453 pasos. [La comparación de marcha](../marcha_isla.py) coteja con DOS 178 muestras de diez tramos, con las dos posiciones del fuerte y los recorridos de ida y vuelta en la cima y la charca. El punto de entrada 847 del fuerte se proyecta de (319,123) a (308,117). La marcha de [la visita](../../game/cinematics/visita_herman.hpp) aplica la escala 140 en la cima y tramos directos en las entradas fuera del mapa. Las rutas por zonas usan el reloj del resto de personajes. Las pruebas web cubren cima, plaza, playas y fuerte. La presencia, las posiciones y el retorno del control se observan en la adaptación. No se midió en DOS cada gesto de habla ni la orientación heredada entre visitas.

**Línea 185 y cumbre. Corregido y probado.** [La caída](../cumbre.py) compara con los bucles de LS 205 las 388 muestras de posición y rotura obtenidas de [C++](../cumbre.cpp). [El lanzamiento](../lanzamiento_isla.py) ejecuta LS 200 a 202 en el planificador de DOS e intercepta las órdenes de movimiento y sonido hasta el impacto. Coinciden 328 órdenes y siete tiempos de llegada, 183, 189, 192, 195, 198, 201 y 204. El efecto 44 empieza en 18 y 105, el 45 en 123. No se infiere la amplitud del temblor de cámara de la duración de nueve pasos.

**Nota de la terraza. Corregida y probada.** EN de la sala 16 en 0056–006D devuelve el objeto 291 tras el primer lanzamiento si no se ha leído la segunda nota. Antes, leer la primera ocultaba la segunda de forma permanente. El cotejo de [los bytes de los discos](../reloj_isla.py) comprueba LS 202, las dos advertencias de SC 161, la relectura ordenada de SC 162 y el nombre del inventario al llegar a ocho notas en SC 163. Las [pruebas nativas](../../tests/debug.cpp) lanzan contra el barco y contra el platanero, comprueban el texto al volver y la carga posterior. Si al leer aún no había caído la fruta, el bit 538 conserva la advertencia del platanero aunque caiga después. No se comparan las celdas del traje de lectura 68 en ambas configuraciones de disco. La adaptación usa una pose común de lectura en la terraza y las demás salas se comprueban por inventario y texto.

En [la ruta de juego](../../tests/recorrido.cpp) el ángulo 2 hunde el barco y el 4 derriba la fruta. [La prueba de depuración](../../tests/debug.cpp) comprueba ambos resultados e inventario, además de los demás ángulos. La pérdida se obtiene accionando el mecanismo y lanzando la roca. La ejecución de los guiones de lanzamiento termina al impactar. Véase [el contraste de LS 207](finales.md) para el plano posterior y el regreso con Herman.
