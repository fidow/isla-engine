# Sonido en apertura, embarque, final y recarga

Esta segunda pasada amplía [la medición de cocina y de efectos](auditoria_sonido.md) y [los resultados por caso](fidelidad/cierre-sonidos.md). La [evidencia numérica](auditoria_sonido_rutas.json) separa las tres rutas de la copia en ejecución, las ocho cargas del jugador, las once acciones de la cartela, los cuatro perfiles de arranque y la salida de Isla. Se guardan tiempos, identificadores y medidas de nivel. No se exportan pistas de audio.

Los niveles del motor en esta nota corresponden a la segunda pasada. La [medición posterior de la mezcla y el reloj](auditoria_sonido_mezcla.md) conserva el contraste antes y después del ajuste de las voces y vuelve a comprobar la salida de SDL.

## Qué se comparó

La [sonda de la partida](auditoria_sonido_rutas.py) lee una vez por cuadro la cola, las marcas de recurso, la pista del controlador, los tres grupos de efectos y la ranura de SC 156. La función 12B42 conserva el identificador de la partitura multiplicado por cuatro en el desplazamiento 0160 del controlador. Se exige además un puntero distinto de cero. Dos marcas de recurso simultáneas pueden corresponder a una petición que todavía está esperando.

Cada tramo se ejecutó en un proceso nuevo con [el núcleo de referencia](partida_vga.py), VGA, 2.750 ciclos y PCM estéreo de 48.000 Hz. Las órdenes breves que no crucen un límite de cuadro pueden escapar al muestreo de unos 14,27 ms. Los contadores de órdenes son mínimos observados. El pico es el máximo absoluto de muestra. El RMS usa ambos canales. El umbral para inicio y fin es 0,0003 de escala completa. Una cola audible puede continuar después de desactivarse la pista. Los intervalos de silencio publicados requieren al menos 500 ms de bloques completos por debajo de ese umbral.

| Tramos de la copia | T-CMO continua | T-OMC con recargas | H-MCO con recargas |
|---|---:|---:|---:|
| Cuadros de los cinco tramos | 80.676 | 81.028 | 81.721 |
| Cuadros con partitura y algún grupo de efecto activos a la vez | 0 | 0 | 0 |
| Peticiones de efecto vistas mientras sonaba música | 4 | 4 | 4 |
| Tramos con el controlador 3 | 5 | 5 | 5 |

Son 243.425 cuadros observados. El arranque se repite desde cero y la iglesia temprana usa la misma acción desde la marca posterior al circo. Los otros tres tramos repiten las entradas físicas de cada partida desde la cubierta fantasma, la inmersión y la cerveza del final. La [sonda nativa](auditoria_sonido_sdl.cpp) mide por separado once pistas del motor a 44.100 Hz. No se equipara el nivel de un tramo parcial al RMS de dos vueltas completas.

## R51

**Coincide la duración principal de AD 47, con diferencias de espera y liberación.** En la [prueba de las dos celdas](auditoria_sonido_reja.py) se restaura `otis_grog` en cada una de las tres rutas. Se usa la jarra 375 con la reja de Otis o con la otra celda tras 15 esperas de 0 a 64 cuadros. Se comprueba que se activa el bit 76 o 134 esperado. Se repiten los 90 casos en procesos independientes. El [registro](auditoria_sonido_reja.json) recoge los ataques de ambas pasadas y el detalle de la segunda. Los tiempos se cuentan desde la primera marca de ocupación del recurso 47. Los campos de voz y señal son muestras a 48.000 Hz. Las ventanas RMS se numeran desde 0 y se incluyen ambos extremos.

| Medida en la segunda pasada | Reja de Otis | Segunda celda |
|---|---:|---:|
| Cuadros con 47 en la cola, de mínimo a máximo | 2 a 3 | 1 a 2 |
| Primera muestra sobre 0,0003 en ms | 33,27 a 48,81 | 18,81 a 36,06 |
| Mediana de la primera muestra en ms | 42,46 | 25,88 |
| Duración con RMS sobre 0,001 en ms | 1.200 a 1.203,33 | 1.200 a 1.203,33 |
| Cola sobre 0,0003 desde el apagado observado en ms | 11,10 a 204,38 | 9,85 a 238,92 |

**Cola del juego y activación de voz.** Se lee la cola en 768E, la marca en 5B18 + 47, el grupo del controlador en 0176 y su referencia en 01CE. La copia de registro B0 en 048C + B0, actualizada en 1319A antes de la escritura al puerto, distingue el encendido del simple encolado. La desaparición transitoria de la marca durante la asignación en uno de los 90 casos no apaga la voz. En los 90 el apagado y el fin definitivo de la marca se observan en el mismo cuadro.

**Límite del retardo del mezclador.** Cada par `key_on` acota el cambio de B0 entre dos muestras de estado separadas unos 14,27 ms. Si el retardo conjunto desde ese cambio hasta la primera señal fuera fijo, debería caber en todos los intervalos `[first − key_on[1], first − key_on[0]]`. En la primera pasada quedan de 85 a 102 muestras posibles, 1,77–2,13 ms. En la repetición el límite inferior es 85 y el superior 65. No hay un valor común. Los registros `previous_onsets` dan celda, espera, ambos extremos y primera señal. Se distinguen la espera en cola y la liberación. La medición por cuadro no separa con exactitud tarjeta, mezcla y entrega del bloque.

**Duración y liberación.** En ambos destinos el [motor](../engine/audio/effects.hpp) dura 361 ventanas de 1/300 s sobre −60 dBFS RMS. En VGA dura 360 o 361. La prueba exige un margen máximo de una ventana. Las muestras individuales aún superiores a ese umbral terminan de 15,35 a 29,63 ms antes del apagado observado. Los 200 ms posteriores dan entre −76,70 y −65,54 dBFS RMS. El motor termina en la muestra 55.533 de 44.100 Hz, 1.259,25 ms desde la orden directa. La [medición anterior](auditoria_sonido.md) usa un umbral más bajo, 0,0003, y contiene el tiempo de cola de la escena.

**Prueba aislada de la cola débil.** Con las 174 escrituras del controlador local y el [operador de laboratorio](auditoria_opl.c) sin mezclador, se desplaza únicamente el apagado final de A0 y B0 entre −360 y +360 muestras a 44.100 Hz en 31 posiciones. La cola sobre 0,0003 varía de 14,40 a 157,32 ms con escritura inmediata y de 14,56 a 158,71 ms con búfer de registros. Sin desplazamiento mide 38,89 y 22,97 ms. La primera señal llega 1 o 27 muestras después del encendido. Este ensayo comprueba que la liberación variable también existe sin mezclador. No atribuye toda la cola de la partida al operador ni impone una espera fija a las dos rejas.

## R73

**Coincide el orden del controlador.** Tras la presentación 110 vienen el mirador 108 y el título 104. Se observaron 28 cuadros con las marcas de 104 y 108 a la vez en los tres arranques. La identificación por puntero permite distinguir el relevo de las pistas. Las dos primeras fronteras de 108 llegaron a los 23.242,77 y 23.071,54 ms en la primera ruta. En Isla miden 23.152,49 y 22.989,77 ms.

**Diferencia de reloj medida.** La presentación 110 duró 98.749,67 ms frente a los 91.661,25 ms del reproductor de [Isla](../engine/audio/music.hpp). La primera muestra sobre el umbral apareció a los 148,46 y 114,22 ms, con RMS de −19,37 y −20,53 dBFS en las respectivas ventanas. Se midió el avance de los contadores de 12DF4 y 12E09 del controlador. En los cuatro perfiles la última lectura anterior al fin fue el pulso 32.705, inmediatamente antes del pulso nominal 32.706. En el perfil de 2.750 ciclos se observaron 197 intervalos entre cuadros sin avance y 96 lecturas con incremento fraccionario o irregular. La duración real cambia sin perder la última parte de la secuencia.

| Ciclos configurados en el núcleo | Duración de 110 en ms |
|---:|---:|
| 2.500 | 98.735,40 |
| 2.750 | 98.749,67 |
| 3.000 | 98.721,15 |
| 3.500 | 98.592,73 |

La [traza aislada de eventos](partituras_ad.py) precede a esta medición y ya contrastaba los ataques y finales. La ejecución completa incluye el coste de las operaciones de la máquina y el mezclador. Sin una medida independiente de cada interrupción y de la máquina física queda sin atribuir parte del desfase. No se añade una espera de siete segundos al motor.

## L96

**Corregidos los controles de la primera cartela.** En la [comparación de once entradas](auditoria_sonido_cartela.py), el botón izquierdo y el derecho, pulsados durante seis o veinticuatro cuadros de vídeo, mantienen la cartela. Lo mismo sucede con Intro. También se ensayaron un clic izquierdo en el ciclo 5 y otro derecho en el 87. Escape sí interrumpe el título. El [control de entrada](../game/rooms/costa.hpp), la [prueba nativa](../tests/costa.cpp) y la [prueba web](../tests/web.py) respetan esta distinción. Se conserva la [verificación de las 92 imágenes](partida_web_inicio.md#l96--cartela).

Una [sonda de entradas adicional](partida_web_controles.py) distingue los dos botones en un mismo ciclo, que sí interrumpen la cartela, de dos clics separados por nueve refrescos, que la mantienen. El [guardado del mirador y la cartela](partida_web_guardado.md) devuelve las pistas 108 y 104 al puntero 153 al cargar. La partida de la cartela tiene 19.254 bytes y la del mirador 19.275 bytes.

| Acción | Ciclos de cartela | Cuadros desde la entrada en 96 hasta 33 |
|---|---:|---:|
| Completa, Intro o cualquiera de los seis clics | 92 | 698 |
| Escape en ciclo 5 | 6 | 82 |
| Escape en ciclo 46 | 47 | 377 |
| Escape en ciclo 87 | 88 | 670 |

En la pasada completa, el cuadro 0 de LF 96 conserva 108. A los 7 cuadros, 99,88 ms, se ve la petición de 104 durante 108. A los 35 cuadros, 499,38 ms, el controlador ya identifica 104. A los 683 cuadros termina. La lectura del controlador abarca 9.245,75 ms. La primera entrada en LF 33 llega en el cuadro 698, a los 9.959,15 ms. Los últimos 255,96 ms con señal después del cambio de sala van seguidos de más de diez segundos de silencio. En los tres saltos la cola dura entre 210,31 y 549,79 ms. No hubo grupos de efectos activos. La salida se mide sobre la mezcla, de modo que no se atribuye la primera muestra a una de las pistas que se relevan.

En Isla 104 termina en la muestra 405.037, a los 9.184,51 ms. La consulta cada tres pasos redondea la espera a 276 pasos y 92 ciclos. A la entrada al muelle el selector deja la música vacía tanto en la ruta completa como al saltar. Los tiempos de carga de la copia y la cola posterior al corte no forman parte del recuento de 92 ciclos. El [contraste de interrupciones](auditoria_sonido_mezcla.md#r73) explica la diferencia entre el reloj del controlador y las muestras emitidas.


## R105

**Coinciden las prioridades y la reentrada.** En el tramo de la cubierta hasta la raíz, las tres ejecuciones alternaron seis intervalos de 111 con las salas silenciosas y con el tema 53 de la caja. Se detectaron una petición del efecto 2 durante 111 en cada ruta y ninguna activación simultánea de un grupo de efectos. Fuera de la música se activaron 2, 51, 52, 54, 55, 56 y 58. Este último entró en 45, 47 y 40 intervalos de grupos activos. Las cifras del primer y último tramo de cubierta son parciales, pues se restaura con 111 ya en curso y la toma concluye poco después de salir de la bodega.

En T-CMO el primer intervalo medido de 58 dura 456,58 ms y alcanza −14,59 dBFS de pico. El silencio entre grupos incluye al menos un tramo de 19,72 s. En el recorrido de la caja, 53 se mantuvo entre 1.783,50 y 1.783,52 ms. El primer sonido llegó entre 150,08 y 156,63 ms. El motor da 1.702,95 y 152,18 ms. El [selector de sala](../game/rooms/costa.hpp), la [ruta nativa](../tests/debug.cpp) y la [prueba de audio web](../tests/audio_web.py) cubren la alternancia entre tema, silencio y efectos. La diferencia de 81 ms durante el aviso se mantiene como medida directa del equipo emulado.

## R133

**Corregida la posición de reproducción.** La [selección de la pista](../game/rooms/costa.hpp) mantiene el reloj de 117 y 118 durante la entrada en créditos. Al silenciar y reactivar M, el reproductor recupera la posición de la pista en curso. El [ensayo nativo](../tests/isla.cpp) compara la posición durante los créditos. La [carga del jugador](../game/partida.hpp) reinicia la pista presente, según las mediciones de F5 detalladas en R201.

| Medida desde la activación del controlador | Tres partidas VGA en ms | Isla en ms |
|---|---:|---:|
| Duración de 117 | 56.444,46 a 56.458,75 | 56.260,66 |
| Primera vuelta de 118 con espera | 44.173,92 a 44.173,94 | 43.917,46 |
| Segunda vuelta de 118 | 43.988,46 a 44.031,25 | 43.761,09 |
| Primera vuelta de 100 al final | 30.690,60 a 30.690,63 | 29.824,83 |

En T-CMO y T-OMC el controlador sigue reproduciendo 117 al entrar en LF 0 y pasa a 118 unos 77 cuadros después. En H-MCO ya había empezado 118. En las tres llegadas a la sala negra se conserva la pista activa hasta que corresponde el relevo. La medición de T-CMO da −16,00 dBFS de RMS en 117 y −19,27 en el tramo de 118. Isla da −17,39 y −19,05 respectivamente. Se conserva la diferencia de timbre y del reloj de salida como limitación.

## R135

**Coincide la ausencia de efectos en los créditos.** Se encontraron los grupos 17, 18, 19 y 20 durante los fuegos de las tres rutas. Hubo dos peticiones por recorrido durante la música que no llegaron a ocupar un grupo del controlador. A partir de la última llegada a LF 0, se tomaron estas muestras de la ejecución original.

| Ruta | Cuadros en LF 0 | Actividad de 159 | Cuadros con efectos activos |
|---|---:|---|---:|
| T-CMO | 8.762 | Ranura 6, estado 130 continuo | 0 |
| T-OMC | 8.767 | 61 inicios en ranura 4, estado 2 | 0 |
| H-MCO | 8.760 | 61 inicios en ranura 4, estado 2 | 0 |

La actividad del guion fuera de plano no implica sonido. La única orden vista en la cola durante los créditos fue 100 en las dos ramas con inicios de SC 159. En las tres, la ranura 2 de SC 156 pasó de 2 a 130 entre los cuadros 77 y 80 desde la marca inicial de la cerveza y siguió congelada. El [control de grupos](../tests/efectos.cpp) comprueba las peticiones de efecto durante 117 y 118. Las mediciones por fotograma no pueden contar las peticiones que desaparecen entre dos lecturas.

## R165

**Corregida la continuidad del muelle, D071.** En T-CMO la inmersión empieza sin sonido. Tras 112,02 s de la toma aparece señal. El controlador activa 117 en el cuadro 7.840 de la traza, antes del cambio de LF 83 a LF 33 en el 11.266. Pasa a 118 en el 11.803. La calle LF 35 llega en el 12.399 y se miden 10,32 s de silencio después de la cola de sonido. Se detectan luego 115 y 112. Las tres ramas muestran el mismo orden. La duración de 117 en la escena fue de 56.515,79 a 56.530,08 ms.

El [reloj de la escena](../game/cinematics/muelle.hpp) sigue contando después de la primera entrada en 118. Un salto de juramento no reinicia un bucle ya activo. Los [ensayos de pueblo](../tests/pueblo.cpp) cubren el relevo, el final tras cambiar de sala, el guardado en cada pista y una reanudación después de 1.400 pasos del bucle. La [prueba del muelle en el navegador](../tests/audio_muelle.py) verifica el silencio antes de la declaración y al salir al mirador.

**Límite de SC 156.** En la primera ruta se lee el estado 130 en los intervalos 68–828, 834–904 y 912–3.231 desde la marca de inmersión. En Isla se suspenden los sorteos por la fase de la secuencia desde que se levanta el ídolo hasta el final de las noticias. Los breves cambios de estado de una ranura dentro del mismo ciclo no determinan por sí mismos que haya ocurrido un sorteo.

## R187

**Coinciden las dos reglas de entrada que dependen del momento del juego.** Antes de la boda, 103 solo se inicia durante la visita a la iglesia. Tras la marca posterior al circo se midieron 14.624,77 ms de actividad y el primer sonido a los 99,31 ms en las tres tomas. La [prueba de la iglesia](../tests/iglesia.py) comprueba las dos salidas. En el regreso, 103 entra ya en la calle alta y conserva la posición al cruzar la puerta. Los [1.280 cuadros de continuidad](auditoria_sonido.md#música-y-transiciones) corresponden a esa segunda visita. Al recuperar en la calle alta se vuelve a iniciar 103.

## R198

**Corregidas la forma y la separación de voces.** La [calibración](auditoria_sonido_calibracion.py) reúne [cuatro medidas en partida y diez del operador de laboratorio](auditoria_sonido_calibracion.json). Para el cruce del cable en las dos direcciones se seleccionan las 40 primeras diferencias de muestra de la señal y se busca otra aparición entre las posiciones 64 y 279. En ambos casos se obtiene una correlación de 0,991014 con retardo de 192 muestras a 48.000 Hz. La siguiente repetición del primer ataque se detecta en 339. El motor mezclaba las dos voces desde el mismo instante.

El [reproductor de efectos](../engine/audio/effects.hpp) separa ahora los ataques de líneas consecutivas cuatro milisegundos, 176 muestras a 44.100 Hz. La aplicación a otras voces es una aproximación. El cable permite separar ambos ataques porque sus registros iniciales son iguales. También se corrigieron el uso de las dos muestras anteriores en la realimentación, la escala de fase y el ataque de velocidad máxima. La [onda 2](../engine/audio/music.hpp) usa el seno rectificado. La sustracción de 0,63662 atenuaba las señales que usan esa forma, especialmente el cañón. El contraste con la [onda 3 y las prioridades de efectos](auditoria_sonido.md#controlador-y-señal-aislada) se mantiene separado.

| Primer segundo, dBFS | Pico RMS de la copia | Pico RMS de Isla | RMS de la copia | RMS de Isla |
|---|---:|---:|---:|---:|
| Cable, ida | −14,02 | −14,44 | −20,28 | −20,46 |
| Cable, vuelta | −14,18 | −14,44 | −20,32 | −20,46 |
| Cañón vacío | −29,50 | −29,86 | −30,53 | −30,61 |
| Cañón ocupado | −29,56 | −29,86 | −30,62 | −30,61 |

El pico es el máximo del RMS de ventanas de 1/300 s. En la primera revisión el cable daba −11,81 y −15,59 dBFS de pico y RMS, y el cañón −36,71 y −37,76. La [prueba nativa](../tests/efectos.cpp) comprueba los cuatro nuevos niveles, la separación de las voces y ambas formas de onda. En laboratorio se midió la pendiente del logaritmo de los máximos absolutos de una señal de prueba para diez pares de bloque y velocidad de caída. La ecuación de velocidad media del motor dista menos del 2 % en esos puntos. Quedan sin cubrir combinaciones distintas de velocidad, nivel de sostenimiento y sensibilidad del operador.

**Selección de controlador medida.** La dirección 2286 del segmento de datos conserva el valor 3 antes y después de F5. La variable 48 pasa de 3 a 60.879 en las cargas observadas. Se conserva el par en el informe. Para identificar la tarjeta de la toma se consulta el controlador. No se interpreta el cambio de la variable como una sustitución de tarjeta.

## R201

**Corregida la recuperación del jugador, D076.** La [sonda de guardado](auditoria_sonido_guardado.py) usa [el menú de F5](guardado_vga.py) de la copia en ejecución. En siete casos con música, el puntero se pone a cero y reaparece en 153. La orden del muelle se verificó también guardando con 117, dejando que sonara 118 y recuperando el guardado. Se reinicia 117. En el agua se observaron 33.158,96 ms sin sonido durante toda la prueba.

| Escena | Pista al guardar | Puntero al abrir F5 | Pista al recuperar | Intervalo sin puntero en ms |
|---|---:|---:|---:|---:|
| Agua | 0 | 0 | 0 | Sin pista |
| Cubierta | 111 | 1.991 | 111 | 898,90 |
| Calle de la iglesia | 103 | 221 | 103 | 841,81 |
| Carta | 117 | 4.948 | 117 | 770,48 |
| Muelle antes del cambio | 117 | 5.646 | 117 | 841,81 |
| Muelle después del cambio | 118 | 941 | 118 | 841,81 |
| Epílogo antes del cambio | 117 | 1.085 | 117 | 1.526,69 |
| Epílogo después del cambio | 118 | 2.889 | 118 | 970,23 |

La [orden de cargar del jugador](../engine/platform/main.cpp) llama a [loadPlayerGame](../game/partida.hpp). Esta conserva la pista sonora del guardado y la inicia desde el principio. La deserialización interna con loadGame mantiene la posición precisa. Se admiten partidas anteriores sin el sufijo de posición. Las [pruebas de pueblo](../tests/pueblo.cpp) y [de depuración](../tests/debug.cpp) verifican ambas vías, la transición posterior y el rechazo de posiciones incompatibles.

**Salida de SDL en Windows y Linux.** La [sonda de mezcla](auditoria_sonido_sdl.cpp) abre el dispositivo virtual estéreo de SDL a 44.100 Hz. Se observaron 26 ventanas de 600 ms, cada una tras 200 ms de adaptación. La pausa, el silencio y la parada dieron cero. En las primeras 8.192 muestras enviadas al recuperar desde M, el error máximo respecto de la reproducción continua fue menor que 0,0000001 para 110, 117 y 118. En los cuatro cambios de sesión de 103, 111, 117 y 118 fue exactamente cero respecto al principio de la misma pista. En [Linux bajo WSL](auditoria_sonido_linux.json) también pasaron las 26 ventanas. Coinciden con Windows la primera muestra, el fin, el período y los niveles redondeados a 0,001 dB de las 11 pistas del ensayo. Los recuentos de muestras por ventana cambian con la programación del dispositivo virtual.

**Pruebas funcionales del navegador.** En Chromium con la compilación web43 pasaron [la cartela](../tests/web.py), [presentación](../tests/presentacion.py), [cocina](../tests/audio_cocina.py), [el jarrón](../tests/jarron.py), [muelle](../tests/audio_muelle.py), [retrato](../tests/audio_retrato.py), [escenas de audio](../tests/audio_web.py) y [despacho](../tests/audio_despacho.py). Se midió cero en el silencio del retrato y en la salida del muelle al mirador. Al recuperar el menú del retrato con 118 el pico del grafo fue 0,28154. Las ocho pruebas incorporan la corrección de la onda 2 y la separación entre voces. En el muelle se midió un pico de 0,40042. El reloj pasó de 150 a 170 mientras M silenciaba la música y de 222 antes de recuperar a 7 después de la carga. En cocina se midió 0,02210 antes del vertido, 0,17653 al verter y 0,02210 al volver al hervor. Los [dos recorridos de WebAssembly](../tests/recorrido_web.py) se completaron con 786 y 725 guardados. No se midieron la salida física del ordenador ni los altavoces.

## Reproducción

Se necesitan la copia de usuario en `MONKEY`, la preparación del [núcleo de partida](partida_vga.py), los estados de las [tres rutas completas](partida_completa_vga.py), NumPy y las dependencias de [la primera medición](auditoria_sonido.md#reproducción). Para la sonda de SDL se usó MSVC x64 con la cabecera generada `recursos.hpp` y la biblioteca estática de SDL 3.2.20. Ajustar los directorios si la biblioteca se generó en otro árbol.

```powershell
$build = "build/win"
$include = "$build/_deps/sdl3-src/include"
$lib = "$build/_deps/sdl3-build/Release/SDL3-static.lib"
cl /nologo /MD /std:c++20 /EHsc /O2 /bigobj /utf-8 /I. "/I$build" "/I$include" /Fobuild\niveles.obj /Febuild\niveles.exe research\auditoria_sonido_sdl.cpp /link /STACK:33554432 "$lib" kernel32.lib user32.lib gdi32.lib winmm.lib imm32.lib ole32.lib oleaut32.lib version.lib uuid.lib advapi32.lib setupapi.lib shell32.lib dinput8.lib winspool.lib comdlg32.lib
python -B -X utf8 research/auditoria_sonido_evidencia.py --states build/partidas --native build/niveles.exe > build/sonido_rutas.json
```

Para comprobar la salida virtual de Linux, con GCC 13 y SDL ya compilado en `build/linux`, se puede usar la misma sonda. Los archivos de texto contienen únicamente medidas.

```sh
base=build/linux/_deps
g++ -std=c++20 -O2 -I. -Ibuild/linux -I"$base/sdl3-src/include" research/auditoria_sonido_sdl.cpp "$base/sdl3-build/libSDL3.a" -lm -pthread -ldl -o build/niveles_linux
ulimit -s 32768
build/niveles_linux --tracks > build/pistas_linux.txt
build/niveles_linux > build/niveles_linux.txt
```

El [informe conjunto](auditoria_sonido_evidencia.py) exige las tres subcarpetas `T-CMO-continua-b`, `T-OMC-recargas-b` y `H-MCO-recargas-b`, cada una con `original.json` e instantáneas de la ruta. La cartela se puede comprobar sin instantáneas. Los siguientes comandos aíslan la cartela, la carga de usuario y el final.

```powershell
python -B -X utf8 research/auditoria_sonido_cartela.py
python -B -X utf8 research/auditoria_sonido_guardado.py --states build/partidas/T-CMO-continua-b
python -B -X utf8 research/auditoria_sonido_rutas.py --states build/partidas/H-MCO-recargas-b --scene creditos
```

Para repetir R51 con los mismos estados y la sonda de efectos se puede usar el siguiente comando. Si `--states` apunta a una sola carpeta con `otis_grog.estado`, se ensayan solo sus dos rejas.

```powershell
python -B -X utf8 research/auditoria_sonido_reja.py --states build/partidas --repeat --probe build/sonido.exe --opl build/refopl.dll > build/sonido_reja.json
```

Para la calibración se necesitan el medidor `sonido.exe` y la biblioteca `refopl.dll` de [la primera medición](auditoria_sonido.md#reproducción). En una carpeta de trabajo reunir `canon_cargado.estado`, `mar_poste_1.estado` y `mar_poste_2.estado` de [las pruebas del barco y los postes](auditoria_mar_efectos.py).

```powershell
python -B -X utf8 research/auditoria_sonido_calibracion.py --states build/postes --probe build/sonido.exe --opl build/refopl.dll > build/sonido_calibracion.json
```

Se comparan el orden, la continuidad y las tolerancias señaladas. Los tiempos de las escenas pueden variar uno o más cuadros al repetir la misma secuencia y el número de valores de salida de SDL depende de los bloques que entren en cada ventana.
