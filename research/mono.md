# Encuentro del mono en la parte III

Véanse las [mediciones y limitaciones de esta revisión](fidelidad/isla.md#mono-y-marcha).

## Sorteos de la isla

La [sonda](azar_isla.py) ejecuta la instrucción de espera de LS 200 de la sala 2 y el reloj de DOS con cada valor de 40 a 70. Son de 7 a 12 ciclos, según la división entera entre seis más uno. El mono elige el destino, llega y después sortea la demora. El guardado del mapa conserva si aún debe sortearla.

La entrada de la sala 21 elige la variante de 281. LS 200 sortea un paseo, un giro o la subida al árbol. El giro mantiene la pose durante las 22 cesiones de 0050 a 0065. Para contrastar el consumo se ejecuta una decisión del claro seguida de SC 165, que también sortea cuando el contador ya supera siete. Los 22 objetos se prueban con nueve valores iniciales de la variable 355. Se comparan la variante, la decisión, la frase, el contador y los dos registros. El ensayo aísla estas decisiones y omite la marcha, el tiempo de entrada y los demás guiones intercalados.

El mapa, el claro, los saludos, los gestos del poblado y el laberinto comparten el generador. Las partidas antiguas con una sola semilla mantienen su algoritmo anterior.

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
| 2 | LS 200, 202 | El mono camina en torno a (151,126), con desplazamientos aleatorios de −2 a 2 en cada eje y una espera de 40 a 70 unidades del guion. | Se sortean las esperas al llegar. La rejilla de la adaptación no se ha comparado en cada trayecto del mapa. |
| 2 | LS 203, 201 | Pulsar en el mono o en el personaje a menos de cuatro unidades del mono inicia la visita. Se conserva el punto de entrada y se camina hacia (89,101). | Se amplía la zona de clic del mono para facilitar la interacción con ratón y pantalla táctil. |
| 21 | EN, LS 200, 201 | El mono aparece en (214,106). Alterna paseos, pausas y subida desde (73,103). El guion cambia el traje 6 por el 74, espera seis ciclos, sube de 0 a 40 en incrementos de cuatro, baja y espera cuatro ciclos. | Se guarda la fase de animación. La prueba de altura y pose no comprueba cada píxel de las capas. |
| 21 | LS 202, 203, 204 | La fruta admitida corresponde a los objetos 273, 274, 275, 298 y 299. El guion incrementa la variable 144 y usa las poses 9 y 10. Otro regalo provoca una negativa. Mientras trepa hay una respuesta distinta. | Se cotejaron 32 combinaciones de orientación y lado de llegada. |
| 21 | LS 205 | Al mirar, la respuesta cambia en dos y cinco entregas. | Los textos se editan en [playa.json](../game/dialogues/playa.json). |
| 21 | OC 279, OC 280, EX | Ambas salidas restauran el punto del mapa y colocan al mono tres unidades a la izquierda. | Se proyecta a la zona transitable más cercana si el punto cae fuera. |
| 21 | SC 43 | Tras comer se acerca al personaje. Con las cinco entregas permanece cerca al volver al mapa. | En el claro la separación medida es 36. Los desvíos de la rejilla del mapa no tienen una traza completa por sala. |

Las [pruebas nativas](../tests/debug.cpp) validan los estados. Las [pruebas de navegador](../tests/debug.py) usan el juego compilado y comparan los cambios visibles en el inventario y los diálogos. Las dos usan la entrega de fruta adicional del menú de depuración. El [recorrido completo](../tests/ruta_mono.hpp) obtiene y entrega la fruta sin ese menú.
