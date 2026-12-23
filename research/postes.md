# Los postes y el cable de la sala 48

Los listados proceden de `src/salas/DISK_0005/LE/LF_0048/RO`. El controlador general SC 4 está en la sala 10 del primer disco. `python research/meathook.py` verifica las instrucciones, las coordenadas del mapa, el recurso CO 35 y los datos de animación del motor. `python research/sonidos.py --check` comprueba la asignación del efecto 9.

## Qué ocurre al pulsar desde arriba

LS 204 y LS 203 instalan LS 206 como controlador de verbos al terminar la subida y el cruce respectivamente. En 0000 LS 206 solo intercepta eventos de tipo 2, que corresponden a clics en la escena. Elige el poste y el límite vertical según la zona del actor.

| Orilla | Zona superior | Poste propio | Clic en el fondo que ordena bajar |
|---|---|---|---|
| Cercana | 6 | 599 | y mayor que 109 |
| Lejana, junto a la casa | 9 | 598 | y mayor que 55 |

El límite es estricto. En y 109 o 55, respectivamente, un clic sobre fondo vacío mantiene al jugador arriba. Si hay objeto, la altura deja de decidir. El poste propio y los cuatro tramos de cable 602–605 se atienden sin bajar previamente. Los demás objetos inician LS 205.

En 0080 se encadena SC 4 con los tres parámetros originales, también cuando LS 206 no ha ordenado bajar. SC 4 entrega al sistema de acciones el verbo y los objetos en 0451. En fondo vacío solo camina con el verbo 10 y evento 2 en 045B–047B. Por ejemplo, al pulsar la casa 606 desde la zona 9, la misma orden puede bajar al protagonista y abrir la puerta 596. En el motor, `Pole::needsDescent` decide el descenso y `costa.hpp` conserva la acción pendiente hasta tocar tierra.

OC 599 gira a Guybrush a la derecha al mirar desde la zona 6. OC 598 no incluye ese giro. SC 2 en 02B2–02BC permite omitir la aproximación por la clase 8 que activa LS 204. En el motor, mirar el poste lejano conserva la orientación previa, que difiere al llegar por el cable y al subir desde el suelo. Las pruebas nativas cubren la subida y `tests/postes.py` comprueba la llegada por el cable.

## Subida y descenso

Caminar al poste o usarlo ejecuta LS 204 desde el suelo y LS 205 si el actor ya está en la zona superior correspondiente. La excepción de LS 206 para el poste evita iniciar dos bajadas. Mirar el poste 599 desde la zona 6 ordena girar a la derecha (245) antes del comentario. El poste 598 usa el mismo texto sin ese giro.

| Poste | Inicio de subida | Desplazamiento por tramo | Final de subida | Inicio de descenso | Final de descenso |
|---|---|---|---|---|---|
| 599 | (264,128) | 20 píxeles | (248,73) | (248,69) | (264,128) |
| 598 | (154,66) | 4 píxeles | (153,51) | (153,51) | (154,66) |

LS 204 repite tres veces la pose 6 del traje 35 con ocho ciclos de guion por tramo. Tras el tercer desplazamiento, la pose 4 mira a la derecha durante un ciclo de guion. Se habilitan las zonas 6 y 9, se restaura el traje 1 y el protagonista queda arriba mirando a la izquierda. Tras otra pausa se ordena la pose 3, se instala LS 206 y se activa la clase 8 del poste.

LS 205 comienza con un ciclo de guion en la pose 4 y luego reproduce tres tramos de la pose 7. Restablece el traje 1, bloquea las zonas 6 y 9, coloca al protagonista al pie del poste, restaura SC 4 y retira la clase 8. Termina con la orden 246. Ambos destinos del guion están un píxel por encima del borde de sus zonas transitables, en y 129 y 67 respectivamente.

## El efecto 9 y el cruce

EN precarga el traje 35 y el efecto 9. En 0061 de LS 204, `ActorOps` asigna los dos recursos. La capa 3 de la pose 6 tiene ocho imágenes y dos marcas `control120`, que preceden a las imágenes tercera y séptima. El motor reproduce seis pasos sonoros en total. La pose 7 invierte las ocho imágenes sin marcas. La asignación de 0061 figura por separado en `sonidos.json` porque la activación se produce durante la animación.

Al usar el pollo 391 con el cable, OC 602 inicia LS 207. Desde las zonas 0–5 el guion ordena caminar al poste 599 y desde 7–8 al 598. Espera la orden y ejecuta LS 203. Si ya está arriba, pasa directamente a LS 203. La pose 8 del traje 35 prepara la polea. El traje 36 acompaña el trayecto con el efecto 10, que se detiene al llegar. El efecto 12 solo suena al cruzar desde la zona 6. En el otro sentido el bit 480 evita repetir el comentario del regreso.

## Paleta de LS 200 y salida de la sala

EN inicia LS 200 en 0041. Su primera condición termina el guion salvo cuando `VAR_VIDEOMODE` vale 14. En esa variante, los verbos de inventario 101–106 pasan al color de resaltado 12. Los índices 13 y 10 alternan entre los colores (14,12) y (12,14) cada dos ciclos de guion. EX repone ambos índices y restaura el resaltado 13.

El fondo VGA de la sala y la imagen de puerta 596 no contienen píxeles con índices 10 o 13. Tampoco figuran en las paletas de los trajes 1, 35 y 36. La sala 58 en EN 0757–0773 distingue el modo 14 de la rama que modifica los índices 196 y 197. La partida normal conserva la paleta VGA. F10 aplica directamente los [registros EGA](ega.md#registros-de-la-costa-y-del-claro). En VGA, F8, I, 7 permite probar la paleta por separado. Al pasar el ratón sobre una fila de la lista, el texto usa el color 12 en lugar del 13. El propio texto resaltado no parpadea.

`shore::CablePalette` mantiene una copia de la paleta de la escena. El dibujo no avanza el ciclo. Cada pareja de cesiones ocupa seis pasos del motor a 30 Hz. Al salir se descarta la variante y el inventario vuelve al índice 13. En `tests/debug.cpp`, una muestra de cuatro píxeles en VGA y otra de 256 en EGA comprueban dos ciclos. También se prueba la salida hacia el mapa. En el fondo, la puerta y los tres trajes de la escena no se han encontrado puntos dibujados con los registros 10 o 13.

## Reloj de la sala 48

Ejecuta `python -B research/reloj_postes.py` desde la raíz con los archivos de referencia, Capstone y Unicorn. El ensayo usa el código descomprimido y el despachador de la edición española. Se sustituye el acceso al recurso por el bloque extraído del disco. Se inyectan los pulsos del reloj, sin avance rápido, y se interceptan las escrituras en el puerto de vídeo. No se mide el tiempo que tarda el ordenador anfitrión.

SC 1 fija la variable 19 en seis unidades en 0760. Se ensayaron los contadores de 0 a 24 en 003E8. Con menos de 24 pulsos se sigue esperando. Con 24 se despacha el siguiente ciclo, equivalente a tres pasos nominales de 30 Hz según `ScriptClock`. LS 200 se ejecutó desde el inicio durante 32 ciclos en modo 14. Los puntos de reanudación fueron 0035, 0036, 0043 y 0044. En 03C0 se observaron 16 cambios, alternando los dos pares ya cotejados. En modo 19 terminó sin escrituras.

Para medir las demás esperas se entra en el primer código de pausa de cada tramo. La sonda se detiene justo antes de leer la orden posterior. Las repeticiones de las poses se cuentan según las tres vueltas de cada bucle, verificadas por `research/meathook.py`.

| Bloque y posición | Ciclos de guion | Pasos del motor |
|---|---:|---:|
| LS 200, 0034, una fase de la paleta | 2 | 6 |
| LS 203, 00BE, enganche con delay(60) | 11 | 33 |
| LS 203, 00EF, espera en el extremo | 5 | 15 |
| LS 204, 0071, 00AA y 00CE, subida | 3 × 8 + 1 + 1 | 78 |
| LS 205, 006F y 0094, descenso | 1 + 3 × 8 | 75 |
| EN, 0098, cierre al volver de la casa | 2 | 6 |

Las marcas del traje 35 se emiten una vez al entrar en la imagen, en los pasos 6, 18, 30, 42, 54 y 66. En LS 203 se detiene el efecto 10 y se solicita el efecto 12 solo en la ida antes de las cinco cesiones. La espera y el movimiento se miden por separado. La [medición de sonido](fidelidad/sonidos.md) distingue las órdenes y la síntesis. Los recuentos del cable no determinan la latencia acústica del dispositivo ni el tiempo real bajo carga.

El seguimiento del clic de LS 206 es parcial y se limita a las acciones conectadas de la costa.

El [barrido de las salas anchas](fidelidad/comercio.md) compara los límites completos de seguimiento y distingue los cortes de cámara propios de cada guion.

## Movimiento del traje 36

Ejecuta `python -B research/meathook.py` para contrastar las 16 zonas BX y las cuatro filas SA de DISK05.LEC con el mapa editable. Después, `python -B research/cable.py` compara la marcha original con las 75 muestras de `tests/pueblo.cpp`. Los dos ensayos requieren los archivos de referencia. El juego y sus pruebas nativas funcionan por separado.

La sonda coloca BX en memoria y ejecuta DD57–DDA1 para crear las 200 escalas de la primera fila SA. Instala los parámetros de las dos ramas de LS 203 y ejecuta desde 00AF. Desde 00D9 el despachador ejecuta la orden de marcha y la espera en 00E0. Tras cada actualización de actores de B81C se procesa el dibujo y se vuelve al despachador hasta que alcanza 00F4. No se inyectan posiciones intermedias.

| Salida | Zonas | Primera posición tras mover | Destino | Ciclos | Pasos a 30 Hz |
|---|---|---|---|---:|---:|
| Playa | 15 a 10 | (243,24) | (153,43) | 35 | 105 |
| Casa | 10 a 15 | (153,43) | (248,21) | 40 | 120 |

Para el actor 1 se leen X e Y en DS:3D1C y 3D90, zona en 4F55, escala en 38C4 y estado de marcha en 4DCF. El valor 8000 de escala consulta la tabla por Y. Las zonas 10 a 12 usan directamente 40. Las zonas 13 a 15 interpolan de 255 en y=21 a 50 en y=54.

En C0BE se prepara un vector de velocidad con límites 16 y 4. En C22E se conserva la fracción de la posición, se desplaza la velocidad de punto fijo ocho bits a la derecha y se multiplica por la escala. Al alcanzar un vértice se inicia el siguiente segmento en el mismo ciclo. La asimetría procede de la cuantización y del cambio de escala. En el motor, `Pole::CableRide` reproduce la marcha de estas seis zonas contiguas. Los datos de prueba se cotejan cada tres pasos y durante las cinco cesiones posteriores a la llegada.

## Animación y sonidos

`python -B research/cable.py` carga CO 35 y CO 36 del quinto disco y coteja los índices de color, dimensiones, coordenadas y píxeles de los dos atlas. Ejecuta las órdenes de traje, orientación y marcha del guion, así como DAA6, que procesa las capas de cada imagen. La sonda intercepta DE47 tras calcular las coordenadas y antes del escalado y la escritura de vídeo. Las llamadas de audio se registran en 8148 y 0F55:7C92 y se omite la reproducción. El ensayo no mide la señal acústica ni la latencia.

| Tramo | Hacia la casa | Hacia la playa |
|---|---:|---:|
| Enganche con pose 8 del traje 35 | 11 ciclos | 11 ciclos |
| Movimiento con pose 2 del traje 36 | 34 ciclos | 39 ciclos |
| Última actualización de marcha con pose 3 | 1 ciclo | 1 ciclo |
| Pausa con pose 3 | 5 ciclos | 5 ciclos |

La orientación es 3 en la ida y 2 en la vuelta. La pose 8 agota sus cinco imágenes y mantiene la última. Las secuencias de marcha y reposo comparten imágenes, pero la de reposo se reinicia desde la primera. El primer dibujo en el destino se hace antes de que WaitForActor permita continuar. El efecto 10 se solicita al comenzar el desplazamiento y se detiene tras 35 o 40 ciclos. Solo en la ida se solicita inmediatamente el efecto 12. El [controlador AdLib](audio_ad.md) completa el efecto 10 en 612 actualizaciones si no se detiene antes. El 12 termina en 36.

### Desplazamientos entre capas

`python -B research/capas_traje.py` ejecuta DDFC–DE47 para las 3.052 celdas de 120 trajes con un desplazamiento inicial de prueba. Primero suma los acumuladores a las coordenadas de la celda. Después suma dx al acumulador horizontal y resta dy al vertical para la siguiente capa. Hay 184 celdas con desplazamiento. Un recuento estático localiza 315 acciones en 21 trajes con una de estas celdas antes de otra capa. Las capas heredadas de acciones anteriores pueden ampliar este conjunto.

En el traje 36, la capa 4 puede mover las capas siguientes hasta dos píxeles hacia arriba o uno hacia abajo antes de escalar. Las coordenadas calculadas a partir del JSON coinciden con la sonda. Desde 0.62.117 la estructura Cell conserva ambos campos. La prueba de `tests/debug.cpp` recompone la polea a escalas 40, 119 y 255 con los desplazamientos esperados de cada imagen en las dos orientaciones. También sustituye y oculta capas en un traje de prueba reflejado. `python -B tests/capas_editor.py` verifica la composición, la zona de clic, el marco de selección y el arrastre en Chromium. La comprobación de coordenadas antes de escalar no demuestra que la rasterización final sea idéntica a DOS.

[Orientaciones y comprobación de la clase 8 en subida y descenso](fidelidad/mar.md#r167-postes-clase-dinámica-y-usar).
