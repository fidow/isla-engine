# Sonido en apertura, embarque, final y recarga

Esta segunda pasada amplía [la medición de cocina y de efectos](auditoria_sonido.md) y [los resultados por caso](fidelidad/cierre-sonidos.md). La [evidencia numérica](auditoria_sonido_rutas.json) separa las tres rutas de la copia en ejecución, las ocho cargas del jugador, las once acciones de la cartela, los cuatro perfiles de arranque y la salida de Isla. Se guardan tiempos, identificadores y medidas de nivel. No se exportan pistas de audio.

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

| Acción | Ciclos de cartela | Cuadros desde la entrada en 96 hasta 33 |
|---|---:|---:|
| Completa, Intro o cualquiera de los seis clics | 92 | 698 |
| Escape en ciclo 5 | 6 | 82 |
| Escape en ciclo 46 | 47 | 377 |
| Escape en ciclo 87 | 88 | 670 |

En la pasada completa, el cuadro 0 de LF 96 conserva 108. A los 7 cuadros, 99,88 ms, se ve la petición de 104 durante 108. A los 35 cuadros, 499,38 ms, el controlador ya identifica 104. A los 683 cuadros termina. La lectura del controlador abarca 9.245,75 ms. La primera entrada en LF 33 llega en el cuadro 698, a los 9.959,15 ms. Los últimos 255,96 ms con señal después del cambio de sala van seguidos de más de diez segundos de silencio. En los tres saltos la cola dura entre 210,31 y 549,79 ms. No hubo grupos de efectos activos. La salida se mide sobre la mezcla, de modo que no se atribuye la primera muestra a una de las pistas que se relevan.

En Isla 104 termina en la muestra 405.037, a los 9.184,51 ms. La consulta cada tres pasos redondea la espera a 276 pasos y 92 ciclos. A la entrada al muelle el selector deja la música vacía tanto en la ruta completa como al saltar. Los tiempos de carga de la copia y la cola posterior al corte no forman parte del recuento de 92 ciclos.
