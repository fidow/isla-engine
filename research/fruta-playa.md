# Los plátanos de la playa

Véanse las [mediciones y limitaciones de esta revisión](fidelidad/isla.md#mono-y-marcha). Esta nota conserva la descripción del hito anterior.

Recogida implementada en 0.48.0. Desde 0.61.94 el primer impacto en la posición 4 de la [cima](cumbre.md) activa la caída del racimo. Los identificadores se refieren a los archivos extraídos de la copia aportada.

- Disco 7, LF_0020/RO/OC_0273, 003B. La fruta que ya está en la playa se recoge por separado.
- Disco 8, LF_0011/RO/LS_0200, 00ED–018F. El bit 530 registra que la fruta ya ha caído. Se muestra el objeto 278 y se activa su clase 24. Las repeticiones de la escena no deben proporcionar más fruta.
- Disco 7, LF_0020/RO/OC_0278, 002C–0059. Si el primer plátano todavía está disponible se recoge también. El bucle incluye los objetos 274 y 275. Al terminar se oculta 278 y se desactiva la clase 24. Es necesario distinguir fruta caída de fruta recogida.
- En la reconstrucción actual, Landing::banana representa la primera pieza y GroveVisit::extra incluye las dos del poblado y las que se conceden desde depuración. GroveVisit::fed resta las entregadas. No se puede deducir si quedan plátanos en la playa solo con el contador de inventario.

Landing::bunch distingue OnPalm, OnSand y Taken. El sufijo opcional FRUIT después de ROOT conserva la caída (1) o la recogida (2). Las partidas anteriores conservan el inventario y parten de OnPalm. El máximo de cuatro piezas adicionales impide exceder cinco con las ayudas de depuración.

tests/debug.cpp comprueba la recogida individual seguida del grupo, la recogida de las tres piezas a la vez, un segundo evento sin duplicados, la carga antes y después de recogerlas y el total de cinco al interactuar con el cuenco. La prueba llama directamente a la interacción del poblado. [El recorrido continuo y la recarga](fidelidad/cierre-general.md#r193) cubren la caída, la recogida y la entrega al mono. tests/debug.py compara la arena y el inventario en Chromium.

Para probarlo usa F8, Isla, 3, I, 6 y F8. En esta sala la sexta opción activa el evento en lugar de conceder el mini-ídolo. Usa Coger en la fruta al pie de la palmera.

## Seguimiento y prueba continua en 0.53.0

El guion de la sala 11, LS 200 en 00ED, exige la variante 4 y comprueba el bit 530 antes de activar la fruta. Se mantiene la llamada de prueba a dropFruit. Desde la incorporación del lanzamiento se alcanza la transición desde la sala 11 sin depuración.

En la sala 21, LS 203 aumenta el contador 144 y al final inicia SC 43. OC 279 devuelve al mono a tres píxeles a la izquierda de la posición de entrada. En la sala 2, EN 0068 activa LS 202 cuando faltan entregas. Su destino es (151,126). SC 43 mide el desplazamiento del mono respecto al inicio del seguimiento sumando la mayor diferencia entre ejes y la mitad entera de la menor. Con menos de cinco entregas se interrumpe cuando el resultado supera 30. El motor propio resuelve el solapamiento de SC 43 y LS 202 dando prioridad al seguimiento breve y después al regreso. El ensayo en Chromium comprueba la salida, el seguimiento y el regreso al cargar. La prioridad simultánea de los dos guiones no se ha observado en una traza completa de DOS.

SC 43 usa umbrales de 4 y 2 para el mapa y de 96 y 36 para las salas 21 y 12. En 0180–01A4 espera ocho ciclos, 24 pasos, antes de colocar al mono junto al objeto 139. Se conservan las rutas del motor propio y se recalcula el objetivo al caminar. La partida añade FOLLOW para el seguimiento breve y COMPANION para la posición y la espera en la explanada. Ambos son opcionales antes de GAP. Una partida antigua sin estas marcas conserva las piezas entregadas, pero no puede recuperar una espera o un seguimiento temporal en curso.

En tests/debug.cpp la prueba llega a la playa tras recuperar los remos con las cuerdas de depuración. Prepara la caída de fruta y desde allí recorre el resto mediante pulsaciones, con guardado y carga entre destinos. Recoge tres plátanos, viaja al norte, recoge dos del cuenco, escapa por el suelo de la choza, navega hasta la playa inicial, alimenta al mono y cruza al centro y al este antes de entrar en la explanada. Otras pruebas miden el seguimiento tras una sola pieza, el regreso y la restauración de la espera en la explanada. En Chromium, tests/seguimiento.py usa la ranura de depuración para observar el seguimiento breve.

Desde 0.61.95 la prueba adicional de [recorrido](../tests/recorrido.cpp) obtiene las dos cuerdas y hace caer los plátanos mediante el artefacto. Continúa por [la aldea y el mono](../tests/ruta_mono.hpp) sin inyectar objetos y comprueba el regreso al poblado con el miniídolo.
