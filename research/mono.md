# Encuentro del mono en la parte III

[Movimiento de SC 43 en los cinco mapas y la explanada](fidelidad/cierre-isla.md#r200). Las 144 series contrastan 10.740 ciclos con la copia. La continuación desde 32.220 estados del bloque de movimiento se verifica por separado en el motor.

Véanse las [mediciones y limitaciones de esta revisión](fidelidad/isla.md#mono-y-marcha). [La prueba de los rótulos](fidelidad/isla.md#voces-y-rótulos-del-mapa) coteja el centrado de SC 24 en el centro y en ambos bordes del mapa.

## Sorteos de la isla

La [sonda](azar_isla.py) ejecuta la instrucción de espera de LS 200 de la sala 2 y el reloj de DOS con cada valor de 40 a 70. Son de 7 a 12 ciclos, según la división entera entre seis más uno. El mono elige el destino, llega y después sortea la demora. El guardado del mapa conserva si aún debe sortearla.

La entrada de la sala 21 elige la variante de 281. LS 200 sortea un paseo, un giro o la subida al árbol. El giro mantiene la pose durante las 22 cesiones de 0050 a 0065. Para contrastar el consumo se ejecuta una decisión del claro seguida de SC 165, que también sortea cuando el contador ya supera siete. Los 22 objetos se prueban con nueve valores iniciales de la variable 355. Se comparan la variante, la decisión, la frase, el contador y los dos registros. El ensayo aísla estas decisiones y omite la marcha, el tiempo de entrada y los demás guiones intercalados.

El mapa, el claro, los saludos, los gestos del poblado y el laberinto comparten el generador. Las partidas antiguas con una sola semilla mantienen su algoritmo anterior.

## Paseos del mapa

**Corregidos y probados.** En la sala 2, EN 005B–006F fija la velocidad (1,1) del traje 73 y activa LS 202. El mono vuelve a (151,126) antes de empezar a pasear. Antes, la rejilla avanzaba hasta un píxel por paso y redondeaba cada incremento. Con origen (151,126), orientación derecha y destino (153,127) saltaba directamente a (152,127). La rutina de DOS da (151,126), (152,126) y (153,127) en tres ciclos. El motor usa ahora la marcha de las salas y conserva el avance fraccionario entre ciclos de tres pasos.

La [sonda del mapa](mapa_mono.py) lee la velocidad, los destinos y las zonas de los discos. En la primera ranura del banco de marcha coloca un actor con esa velocidad y la escala de la sala. Ejecuta las rutinas originales de proyección, orden y marcha para cada combinación. La [prueba del motor](../tests/mapa_mono.hpp) fuerza los mismos destinos en LS 200 y registra la posición y la orientación al final de cada ciclo. Se comprueba también que durante los dos primeros pasos de cada ciclo no cambie la posición. Ejecutar `python -B research/mapa_mono.py RUTA_AL_EJECUTABLE_DE_TESTS_ISLA` con [el binario de pruebas](fidelidad/isla.md#cómo-repetirlo).

| Bloque | Casos frente a DOS | Ciclos coincidentes |
|---|---|---|
| LS 200 | 25 orígenes × 25 destinos × 4 orientaciones | 7.460 |
| LS 202 | 10 orígenes × 4 orientaciones | 1.220 |

El regreso desde (141,128) tarda 11 ciclos. Desde (151,96) requiere 175 por el desvío de las zonas transitables. La prueba nativa de guardado y carga reproduce este último recorrido en los pasos 0, 5, 222, 524, 525 y 526, y la espera del primer paseo en el 545. El bloque opcional `TINYWALK` conserva el origen, el sentido y el tiempo del tramo. Sin ese bloque se termina el trayecto guardado por versiones anteriores. La prueba rechaza datos incoherentes y comprueba la continuación y el estado del generador durante 60 pasos después de cada carga.

**Límite del seguimiento.** En SC 43 el blanco cambia al moverse Guybrush. La sonda fija cada destino y aísla la marcha, de modo que no reconstruye los cambios de orden de SC 43 en 00E6–013F ni su intercalado con LS 202 después de salir del claro. El seguimiento en marcha conserva la rejilla. La [prueba de navegador](../tests/seguimiento.py) verifica el seguimiento breve, la carga y el reencuentro en el motor.

## Subida al árbol

La [sonda de LS 201](trepa.py) empieza en la espera del actor 2 una vez terminada su marcha hasta el árbol. Ejecuta las pausas, los dos bucles y los cambios de elevación en DOS. Intercepta las órdenes de traje y pose antes de cargar los gráficos. La comparación cubre las órdenes y la altura del actor, no los píxeles de los trajes originales.

| Ciclos | Pose | Elevación |
|---|---|---|
| 0–5 | 6 | 0 |
| 6–16 | 7 | 0 a 40, de cuatro en cuatro |
| 17–27 | 11 | 40 a 0, de cuatro en cuatro |
| 28–31 | 12 | 0 |

El ciclo 32 restablece el traje 6. A 30 Hz el intervalo completo ocupa 96 pasos. El punto de interacción se desplaza con la altura. La prueba nativa guarda en el paso 49 y compara la imagen de la escena al continuar desde la partida recargada. El trayecto a (73,103) se coteja en [marcha_isla.py](marcha_isla.py).

## Entrega de fruta

La [sonda](alimentar.py) ejecuta LS 202 a partir de 0010, tras la espera de los dos giros. Comprueba qué objeto llega a LS 203 y las órdenes de cambio de dueño antes de omitirlas. El planificador de DOS ejecuta las condiciones, el incremento de la variable 144 y las pausas. La sonda registra las poses y la llamada a SC 43 sin cargar los trajes ni ejecutar el seguimiento. En el rechazo termina al comenzar la frase, por lo que la pose del mono tras esa frase queda fuera de la comparación.

| Ciclo | Paso a 30 Hz | Acción |
|---|---|---|
| 0 | 0 | El mono recibe el plátano y adopta la pose 9. |
| 4 | 12 | Guybrush inicia la pose 10. |
| 7 | 21 | Guybrush vuelve a reposo. |
| 13 | 39 | El mono inicia la pose 10. |
| 34 | 102 | El mono vuelve a reposo y se inicia SC 43. |
| 35 | 105 | Termina la secuencia de entrega. |

La prueba nativa elige primero la brújula, que se conserva al aparecer la negativa tras nueve pasos. Luego entrega los objetos 299, 273, 298, 274 y 275 con el teclado y el ratón. Comprueba el inventario antes y después de cada entrega y que no se pueda guardar durante la acción. La comparación abarca 184 muestras, incluidos el inicio y el final de cada intento.

## Encuentro

La referencia de los bloques es [el inventario](cobertura.csv). Las rutas de esta tabla son relativas a la carpeta RO de cada sala. El motor usa [mono.hpp](../game/cinematics/mono.hpp) y [playa.hpp](../game/cinematics/playa.hpp), sin leer los listados durante el juego.

| Sala | Bloques | Comportamiento recuperado | Diferencias conocidas |
|---|---|---|---|
| 2 | LS 200, 202 | El mono camina en torno a (151,126), con desplazamientos aleatorios de −2 a 2 en cada eje y una espera de 40 a 70 unidades del guion. | Se sortean las esperas al llegar. Los [paseos y regresos](#paseos-del-mapa) coinciden en 8.680 muestras de posición y orientación. |
| 2 | LS 203, 201 | Pulsar en el mono o en el personaje a menos de cuatro unidades del mono inicia la visita. Se conserva el punto de entrada y se camina hacia (89,101). | Se amplía la zona de clic del mono para facilitar la interacción con ratón y pantalla táctil. |
| 21 | EN, LS 200, 201 | El mono aparece en (214,106). Alterna paseos, pausas y subida desde (73,103). El guion cambia el traje 6 por el 74, espera seis ciclos, sube de 0 a 40 en incrementos de cuatro, baja y espera cuatro ciclos. | Se guarda la fase de animación. La prueba de altura y pose no comprueba cada píxel de las capas. |
| 21 | LS 202, 203, 204 | La fruta admitida corresponde a los objetos 273, 274, 275, 298 y 299. El guion incrementa la variable 144 y usa las poses 9 y 10. Otro regalo provoca una negativa. Mientras trepa hay una respuesta distinta. | Se cotejaron 32 combinaciones de orientación y lado de llegada. |
| 21 | LS 205 | Al mirar, la respuesta cambia en dos y cinco entregas. | Los textos se editan en [playa.json](../game/dialogues/playa.json). |
| 21 | OC 279, OC 280, EX | Ambas salidas restauran el punto del mapa y colocan al mono tres unidades a la izquierda. | Se proyecta a la zona transitable más cercana si el punto cae fuera. |
| 21 | SC 43 | Tras comer se acerca al personaje. Con las cinco entregas permanece cerca al volver al mapa. | En el claro la separación medida es 36. El [seguimiento del mapa](#paseos-del-mapa) se prueba en el motor con un blanco móvil. |

Las [pruebas nativas](../tests/debug.cpp) validan los estados. Las [pruebas de navegador](../tests/debug.py) usan el juego compilado y comparan los cambios visibles en el inventario y los diálogos. Las dos usan la entrega de fruta adicional del menú de depuración. El [recorrido completo](../tests/ruta_mono.hpp) obtiene y entrega la fruta sin ese menú.
