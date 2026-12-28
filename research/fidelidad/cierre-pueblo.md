# Mêlée. Comprobaciones de fidelidad

Referencias de [ROADMAP.md](../../ROADMAP.md) en `3fa9686`. Los identificadores R indican la línea de esa revisión. Cada resultado se limita al estado descrito.

- **Copia local.** [El reloj y el dibujante originales](../reloj_pueblo.py) se ejecutan por tramos con Unicorn, estados iniciales controlados y 24 pulsos por ciclo. Cada ciclo equivale a tres pasos de Isla a 30 Hz. Las llamadas, las clases y los textos también se cotejan directamente en los recursos. Un cotejo de bytes acredita una orden, sin medir por sí solo el tiempo de ejecución.
- **Motor.** [La traza de C++](../../tests/reloj_pueblo.hpp) coincide con los [557 registros](pueblo.md#reproducción), entre ellos 108 páginas de texto VGA y 188 composiciones por índices. Las pruebas nativas y las de Chromium comprueban además juego, inventario y recarga. Se indican por separado de las comparaciones de la copia.
- **Comparación de color.** [La nueva sonda](../contraste_pueblo.py) coteja con [el dibujo de Isla](../contraste_pueblo.cpp) los fondos de jardín y cárcel, 237 cuadros de trajes sobre transparencia y cinco recortes de la mirilla con su fondo. Coinciden **11.082.240 posiciones RGBA**, incluidas las transparentes. Los bloques de los trajes 13, 19 y 47 se verifican byte a byte contra los discos. El ensayo separa actores para evitar que un color de fondo igual al del traje oculte una diferencia.

## R51

- **Corregido.** En [SC 67](../carcel.md#intervalo-de-corrosión-de-sc-67), el líquido sigue visible en el ciclo 20 de la pose 7 y desaparece en el 21. [La sonda RGBA](../contraste_pueblo.py) compara el traje 47 en (98,127) a escala 238 durante 34 ciclos y en (194,120) a escala 207 durante 37, con Otis ya en la mirilla en el segundo caso. Coinciden 16.557 y 14.875 píxeles opacos. [Grog en Chromium](../../tests/grog.py) cubre los dos destinos y ambas despedidas.
- **Coincide.** [Las órdenes de la cárcel](../luces_carcel.py) inician el efecto 47 en el paso 15 y lo detienen en el 60. [El controlador](medidas.md#efectos) consume 149 actualizaciones en fase inicial. [La medida por fases](cierre-sonidos.md#r51) deja entre 10.617 y 10.897 muestras de silencio en el motor antes de la parada.
- **Limitación.** Las muestras se miden antes de la salida de audio. Falta una grabación de la tarjeta física para comparar su decaimiento acústico.

## R53

- **Coincide.** [OC 381 y 401](../puertas.md) de las salas 29 y 30 comparten la [secuencia interior](../../game/objects/puerta.hpp). [El planificador](../reloj_sonidos.py) mide pose 10 en el paso 3, apertura con efecto 2 en el 9, control en el 12 y cierre con efecto 3 en el 6. [La prueba de la calle](../../tests/puerta_vudu.py) también localiza la hoja en (122,106) y verifica las dos caras de la puerta.

## R67

- **Corregido.** [Las salas 42 y 83](../salida_agua.md) se probaron con el indicador de disco fijo a 1 y a 0. Escalada y salida duran 8 y 4 ciclos con disco, 0 y 0 sin él. El destino común es (245,121). [La prueba web](../../tests/salida_agua.py) confirma el inventario y el regreso al muelle. Los cambios de paleta se detallan en [R161](#r161).
- **Limitación.** Isla ejecuta la variante de recursos precargados. La otra se midió en la bifurcación original, sin intercambio físico de disquetes.

## R107

- **Corregido.** [SC 116 y LS 200](pueblo.md#retrato-de-la-gobernadora) dan 6 pasos de entrada, 33 de parpadeo con el padre primero, 36 de sonrisa y 6 de relajación. Los siete parpadeos y cuatro imágenes se cotejan [en sala 23](../gobernadora.py). Coinciden 20 páginas y 30.572 píxeles de voz y contorno, incluidas las cinco explicaciones. [Chromium](../../tests/gobernadora.py) cubre las cinco elecciones y el regreso.
- **Limitación.** Con el hijo antes que el padre, SC 116 retoma a los 30 pasos. La ocupación de ranuras depende de la partida. Se mide desde la sala 23, sin la lectura de la imagen en disco. Las opciones del jugador se verificaron en el motor.

## R137

- **Corregido.** [Las despedidas](../carcel.md#las-dos-despedidas) se cotejan en [la traza del pasillo](pueblo.md#callejón-y-cárcel). Sin promesa, Guybrush llega a (125,136) a distancia 25 y Otis retrocede hasta (170,136) a distancia 45. Con promesa, Otis pasa por (150,136) y (200,136) y Guybrush acaba en (128,127). Ambas salidas tardan 17 ciclos. Se verifican 51 ciclos de paseo, cruce y giro de Otis y 19 de giros de Guybrush.
- **Coincide.** [Dar y Usar](../grog.py) distinguen el bit 532 y las esperas de 18 y 63 pasos. [La prueba nativa](../../tests/pueblo.cpp#L6473) y [el recorrido web](../../tests/grog.py) incluyen las dos celdas, la retirada de la jarra y la salida con y sin promesa.
- **Limitación.** Las marchas usan una ranura por actor. La posición previa de Otis y el avance manual del texto alteran los solapamientos. [El análisis del bit 532](../carcel.md#dar-o-usar-la-jarra) identifica sus escrituras directas, sin descartar cambios indirectos.

## R147

- **Corregido.** [La consulta](pueblo.md#puertas-y-consulta-vudú) compara las 23 pausas de LS 210 y los tramos de ascenso, desaparición, reaparición y cierre. Con el padre primero duran 25, 31, 26 y 37 ciclos. [Escape](../vudu.md#saltos-y-límites-de-la-reconstrucción) conduce a 0BCA, 12E4 y 07BF, con visión 1, visión 2 y despedida breve respectivamente. [Visiones](../../tests/visiones.py) comprueba las salidas y la recarga. [El reloj del menú](../reloj_adivina.py) confirma cuatro series de 104 ciclos y cambios de postura en 51 y 102.
- **Limitación.** El orden alternativo de ranuras da 24, 29, 25 y 35 ciclos. Se comprobaron los destinos al interrumpir y las once llamadas de color de [los guiones](../vudu.py). Falta una captura continua de la esfera para determinar la imagen intermedia en cada posible pulsación.

## R153

- **Corregido.** [La marcha del sheriff](pueblo.md#callejón-y-cárcel) proyecta (289,116) en (288,117). Los cuatro tramos de 5, 18, 18 y 5 ciclos alcanzan (140,128), a 50 de Guybrush, con escala 242. Sale por el plano 1 a escala 190. [La prueba de la visita](../../tests/pueblo.cpp#L1623) comprueba las cuatro respuestas, la salida anticipada y el regreso de Otis a (54,125) en cinco ciclos.
- **Corregido.** [LS 209](../carcel.md#entrada-y-conversación) abre 419 un ciclo después del giro. En los tres ciclos de la acción 10 y al empezar la 12, la piel de Otis tapaba un píxel del barrote en (61,101). [La sonda](../contraste_pueblo.py) ejecuta las clases 150 y 149 de LS 201, la orden original de apertura y el dibujante VGA. La clase 21 obliga a recortar todas las capas por el primer plano. Tras [corregir el dibujo](../../game/rooms/carcel.hpp) coinciden los 69.120 píxeles de los cinco recortes de 96 × 144. [La regresión](../../tests/otis.cpp) exige color 38 en el barrote, 214 en el hueco superior y el cambio 241 a 242 en (58,101).
- **Limitación.** Las cinco muestras acaban al comenzar la réplica. El tiempo de lectura manual impide inferir de ellas la sincronización de toda la conversación.

## R155

- **Coincide.** En (68,142), [las páginas de los caniches](../contraste_pueblo.py) muestran 70.493 píxeles opacos en 96 ciclos de reposo y 37.140 en los 58 ciclos de comida y sueño. [LS 204](pueblo.md#mansión-y-caniches) imprime quince respuestas cada seis pasos desde el 39. La comparación cubre instante, color y posición con el generador aislado. [El inventario de llamadas](eventos.csv) identifica los efectos. Los ladridos son texto.
- **Corregido.** Al dar carne sin pétalo, Isla borraba la acción 11 en el paso 183. La copia lanza cinco LS 202 en ese paso y cada uno sustituye sus capas tras su propia espera. Con los registros iniciales aparecen las órdenes 4 y 7 en el paso 195, la 8 en el 201 y la 5 y la 6 en el 204. Antes diferían 642, 702, 684, 715, 383, 392 y 212 píxeles en siete cuadros consecutivos. Tras [conservar las capas](../../game/rooms/mansion.hpp), coinciden los doce ciclos desde el paso 183, con 7.448 píxeles opacos.
- **Coincide.** [La sonda de esperas](../contraste_pueblo.py) ensaya las 1.024 combinaciones de cuatro a siete ciclos de los cinco canales. Partiendo del mismo estado al terminar la comida, coinciden las 16 capas durante 8.192 ciclos. [La parte nativa](../contraste_pueblo.cpp) serializa y restaura los canales en los 22 pasos de cada combinación, 22.528 recargas. Se inyectan los retardos sin afirmar que todas las combinaciones se produzcan en una partida.
- **Corregido.** [La prueba nativa de la entrega](../../tests/pueblo.cpp#L4956) guarda y restaura cada uno de los 22 pasos desde 183 hasta 204 y rechaza el marcador fuera de rango. El sufijo opcional `:m` conserva la edad de la transición mientras los canales se reanudan. [El recorrido web](../../tests/mansion.py) cubre el pétalo, el aviso 476 y el regreso con los perros dormidos. La copia reenvía a SC 4 las tres ternas de entrada comprobadas después de retirar el aviso.
- **Limitación.** Los guardados anteriores carecen del instante de esta transición. El orden de reanudación concreto depende de los sorteos que hayan consumido los demás guiones.

## R157

- **Corregido.** [Ambos robos](despacho.md#qué-se-corrigió-y-cómo-se-comparó) se cotejan con [489 ejecuciones y diez marchas](../despacho_dos.py). Coinciden 103 posiciones con orientación, nueve ruidos y los barridos. En LS 215 la marca desaparece en 18, el actor cambia en 87 y sale en 105. [La comparación de la pared](../objetos_dos.py) da 185.472 píxeles RGB iguales en 32 recortes. [Las dos búsquedas](../../tests/escenas.cpp#L173) cubren la rotura y el salto.
- **Corregido.** [Los interrogatorios de la sala 53](pueblo.md#interrogatorios-del-vestíbulo) suman once llamadas, veinte intervalos, tres destinos de Escape y diecisiete marchas en 166 ciclos. Se corrigieron la proyección a (459,121), el regreso hasta X=365 y la respuesta al volver al agujero 886. [El cotejo de textos](../idolo.py) abarca 69 intervenciones, cinco excusas y tres rondas. LS 217 aporta ocho páginas VGA y 9.117 píxeles. [Audio del despacho](../../tests/audio_despacho.py) verifica el silencio al saltar.
- **Limitación.** [LS 208](despacho.md#reproducción-y-límites) recibe fin de efecto en la primera consulta para aislar los retardos de guion. Se excluyen dos poses sustituidas en el mismo ciclo. La comparación de llamadas de [LS 200–202](../despacho.py) comprueba operandos en disco. Falta una grabación continua con lectura, movimientos y sonidos concurrentes. Los atajos para abreviar la rotura o acceder al menú pertenecen a Isla.

## R161

- **Corregido.** [La cuerda](pueblo.md#cuerda-aire-y-salida-del-agua) proyecta las catorce cabeceras a Y=128. X vale 74 para 587–591, 944 y 945, 137 para 586 y 184 para 585 y 946–950. Se corrigió la escalera y la espera hasta alcanzar el ídolo. [La marcha](../reloj_pueblo.py) mide 19 ciclos desde (150,130) hasta (74,128).
- **Corregido.** [El aire](../aire.md) cambia en 14.403, 16.206, 17.109, 17.562 y 18.015 pasos. Se cotejan los índices 4 y 12, doce destellos cada nueve pasos y 86 alturas. [La prueba nativa](../../tests/pueblo.cpp) comprueba las seis acciones del panel, la selección durante 33 pasos, la cancelación, el aviso durante el trayecto y el agotamiento antes de llegar.
- **Limitación.** Si llegada y agotamiento caen en el mismo ciclo, Isla prioriza la llegada. El análisis del orden de las instrucciones y los ensayos aislados no determinan el orden real de las dos ranuras en ese empate.

## R163

- **Corregido.** [Los giros y la profundidad](pueblo.md#fauna-y-paseantes) dan tres ciclos por fase, esperas de 11, 21, 31 y 41 y 72 combinaciones de orden de dibujo. [La prueba web de fauna](../../tests/fauna.py) localiza las cinco olas y tres trajes. La cuerda se ordena con Y=144 antes de elevarse.
- **Corregido.** [Los paseantes](../muelle.md#paseantes-en-la-sala-42) entran en el paso 2.703. Las marchas duran 25 y 21 ciclos. Se cotejaron las duraciones de las quince páginas y 14.909 píxeles de texto. [La prueba de interrupción](../../tests/pueblo.cpp) cubre ambos lados del umbral X=30 al recoger el ídolo.
- **Limitación.** La [trayectoria libre](../fauna.md#alcance-del-motor) depende de sorteos previos. La prueba compara el orden de actores en estados definidos. La coincidencia de una frase del jugador con la de los paseantes requiere la secuencia exacta de entradas de esa partida.

## R187

- **Corregido.** En [la iglesia temprana](../iglesia-temprana.md), LS 200 hace ocho sorteos cada tres pasos. Tras 192 órdenes coinciden 24 máscaras de iluminación. El objeto 837 conserva el estado anterior. [La prueba de guardado](../../tests/pueblo.cpp#L3711) compara 36 pasos tras restaurar y acepta partidas anteriores.
- **Coincide.** [El tema AD 103](medidas.md#música) da 197 notas en la primera vuelta, primer ataque en 4.566 y fin en 2.503.644 muestras. [La prueba web](../../tests/iglesia.py) comprueba música, regreso al silencio, recarga y ambas salidas.
- **Limitación.** Las dos variantes de [altavoz y puerto C0h](medidas.md#altavoz-y-puerto-c0h) terminan en la primera interrupción para el 103. La comparación musical corresponde al controlador AdLib.

## R189

- **Corregido.** En [el callejón](../callejon.md) hay 18 pasos antes de caminar en paralelo. A velocidad (8,2), el sheriff se acerca de X=150 a 175 en cuatro ciclos, retrocede hasta 125 en siete y sale en dieciséis. La advertencia espera dos ciclos tras el giro. La [llamada previa](pueblo.md#callejón-y-cárcel) se corta a distancia 150. Coinciden siete frases con tres cámaras, 5.124 píxeles VGA y seis retardos.
- **Corregido.** [Los bits 481 y 478](../carcel.md#cuándo-aparece-fester) distinguen el encuentro y la presentación de Otis. [El cotejo estático](../carcel.py) revisa 30 entradas del sheriff. [Las respuestas de Otis](../otis_respuestas.py) verifican 2.048 combinaciones de LS 202, once páginas y la lima. [Callejón](../../tests/callejon.py), [cárcel](../../tests/carcel.py) y [Otis](../../tests/otis.py) ejercitan ambas visitas, la despedida anticipada y la persistencia.
- **Limitación.** La llamada se mide con la cámara quieta. La entrada en movimiento se prueba en el motor. La [nota del bit 379](../carcel.md#cuándo-aparece-fester) solo acredita las referencias literales localizadas.

## R200

- **Corregido.** [Las calles 34 y 35](cierre-mirador.md#r200) se cotejan en 66 recorridos, 84 estados de pausa por conversación y 14 con las pruebas terminadas. El aviso del vendedor, el cartel del muelle y las intervenciones del encargado de reservas se verifican por separado. [Los usos del pétalo](cierre-duelos.md#r103) incluyen las dos órdenes de selección de carne y pescado.
- **Corregido.** El [cruce del arco y la reserva](../arco.md#correspondencia-y-límites) conserva tres marcas. Coinciden 44 páginas VGA y [578 muestras de Escape](../escape_reserva.py), con y sin elección previa, incluyendo 16 repeticiones por entrada. El mensaje dura 45 pasos y se puede caminar en el 48. [Arco en Chromium](../../tests/arco.py) verifica el cruce en ambos sentidos y la conversación. [Los caniches de la calle alta](../caniches_calle.py) se cotejan en 231 selecciones antes de la visita, al volver y tras dormirlos.
- **Coincide.** [El jarrón](../jarron.md) se prueba en la sala, recogido y destruido. LS 206 y 210 conservan el cambio de dueño al saltar. En el barril, [las acciones 11 y 3](cocina.md#posturas-del-barril-y-del-vuelo) se verifican en 52 composiciones y cuatro orientaciones. LS 215 tarda 33 pasos entre las órdenes del efecto 48. [Jarrón](../../tests/jarron.py) y [estofado](../../tests/estofado.py) cubren los resultados en pantalla. El [pétalo](../estofado.md#nombres-y-compatibilidad-de-partidas) cambia el nombre de ambos alimentos y activa la clase 134 directamente en la carne. En el pescado la clase depende de la olla.
- **Coincide.** [SC 65](../cocina_dos.py) coincide en 2.935 muestras de desgaste del grog en seis salas. [La prueba de jarras](../../tests/grog.cpp) restaura tras cada paso y [la de fuga](../../tests/pueblo.cpp#L6473) verifica que Dar una jarra vacía antes de Usar otra válida conserva la exclamación. [La rata](../carcel.md#el-paseo-de-la-rata-y-el-repelente) usa 126 esperas posibles. Su velocidad horizontal pasa de 8 a 10 con repelente y su salida de 17 a 14 ciclos. [La prueba web](../../tests/repelente.py) comprueba voz en (180,41) y restauración después de corregir la proyección a (180,121).
- **Corregido.** [La amenaza y el reencuentro](../fuentes_muelle.py) comparan ocho páginas del sheriff, 22 ciclos de marcha y 220 páginas de reunión. [Las voces durante la marcha](../habla_muelle.py) suman 260 trayectos, 4.380 ciclos y 5.191 celdas iguales. [El muelle en Chromium](../../tests/muelle.py) verifica la salida, los límites de cámara y la restauración. La orden de recuperar el ídolo espera a la llegada, tarda 27 pasos y repone la espada en dos tramos de 18. El detalle de la interrupción figura en [R161](#r161) y [R163](#r163).
- **Limitación.** La [cámara y el tránsito](../muelle.md#qué-puede-activar-ese-recorrido) se midieron por trayectos. Para el peatón de la sala 33 se verificaron 49 y 51 ciclos desde posiciones preparadas. Solo se localizó la activación del tránsito en las calles 34 y 35. El trayecto del muelle se puede provocar desde depuración. [La música al recargar](../muelle.md#música-del-reencuentro-y-del-juramento) conserva la señal de inicio, sin el punto de reproducción exacto. Los guardados antiguos de pescado carecen del orden de aplicación del pétalo y la cocción.

## Reproducción

Desde la raíz, en PowerShell para desarrolladores de Visual Studio, con Python, Pillow y Unicorn. Se necesitan los discos de la copia local en `MONKEY/` y las extracciones de `src/salas/`. Las rutas de CMake son de ejemplo.

```powershell
$build = "build/isla-windows-x64"
$bin = "$build/Release"
cmake --build $build --config Release --target prueba_pueblo prueba_escenas prueba_grog prueba_otis prueba_isla prueba_debug prueba_orden_actores
cl /nologo /EHsc /std:c++20 /utf-8 /bigobj /Od /I. "/I$build" research/contraste_pueblo.cpp "/Fo:$build/contraste_pueblo.obj" "/Fe:$build/contraste_pueblo.exe" /link /STACK:8388608
python -B -X utf8 research/contraste_pueblo.py "$build/contraste_pueblo.exe"
python -B -X utf8 research/contraste_pueblo.py --esperas "$build/contraste_pueblo.exe"
python -B -X utf8 research/reloj_pueblo.py --comparar "$bin/prueba_pueblo.exe"
python -B -X utf8 research/escape_reserva.py "$bin/prueba_pueblo.exe"
python -B -X utf8 research/caniches_calle.py "$bin/prueba_pueblo.exe"
python -B -X utf8 research/fuentes_muelle.py --comparar "$bin/prueba_pueblo.exe"
python -B -X utf8 research/habla_muelle.py "$bin/prueba_pueblo.exe"
python -B -X utf8 research/otis_respuestas.py "$bin/prueba_otis.exe"
python -B -X utf8 research/despacho_dos.py "$bin/prueba_escenas.exe"
python -B -X utf8 research/objetos_dos.py "$bin/prueba_escenas.exe"
python -B -X utf8 research/cocina_dos.py "$bin/prueba_grog.exe" "$bin/prueba_pueblo.exe"
python -B -X utf8 research/reloj_sonidos.py
python -B -X utf8 research/entradas_ad.py --check
```

Pasaron los siete ejecutables nativos sin argumentos y las [comprobaciones de los recursos](pueblo.md#comprobaciones-de-los-recursos). Para la entrega sin pétalo y la mirilla se repitieron las pruebas de pueblo y Otis con las correcciones y se contrastaron las páginas RGBA.

Los 17 recorridos de Chromium pasaron sobre el paquete VGA anterior a estas dos correcciones. Para repetirlos con Playwright se sirve la compilación web en `http://127.0.0.1:8138/`. Durante la revisión se usó un puerto temporal de bucle local y un directorio de capturas independiente.

```powershell
foreach ($caso in ("puerta_vudu", "mansion", "repelente", "grog", "callejon", "iglesia", "fauna", "salida_agua", "gobernadora", "visiones", "audio_despacho", "arco", "jarron", "estofado", "otis", "muelle")) {
    python -B -X utf8 "tests/$caso.py"
}
python -B -X utf8 tests/carcel.py --completa
```
