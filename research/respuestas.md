# Respuestas de Guybrush

[El índice de correspondencias de objetos](fidelidad/cierre-general.md#r198) distingue textos completos y fragmentos. Para el tiempo de respuesta y la entrada del jugador véase [R39](fidelidad/cierre-comercio.md#r39).

SC 3 de la sala de archivo 10 toma el verbo explícito o el que estaba seleccionado. La tabla resume el origen de cada texto de [respuestas.json](../game/dialogues/respuestas.json). Los nombres son los que usa el motor.

| Entrada hexadecimal | Condición | Clave |
|---|---|---|
| 0018 | Órdenes 18 a 29 fuera del loro | parrot |
| 0059 | Abrir | open |
| 0089 | Empujar o tirar | move |
| 00A8 | Mirar | look |
| 00D4 | Coger | take |
| 00F4 | Fuera de alcance, código 79 | reach |
| 010E | Otra orden sin efecto | other |

En la casa, OC 486 admite una acción especial por defecto. El túnel 488 solo define Ir a y el tirador 482 solo define acciones ordinarias. Un verbo especial sobre cualquiera de ellos debe dejar disponible la prueba del loro. En la playa, OC 272 tiene una descripción al mirar y llama a SC 3 con 79 en 006B para la acción por defecto. Se conserva el desplazamiento libre con Ir a.

## Cancelación y orden siguiente

**Comparación directa.** `python -B research/cancelacion_respuestas.py` requiere la copia local en `MONKEY`, los listados de `src/salas` y Unicorn. [La sonda](cancelacion_respuestas.py) ejecuta [SC 3](../src/salas/DISK_0001/LE/LF_0010/SC_0003.sc) desde el principio. En 6526 anota cada instrucción, la cola de órdenes, las ranuras activas, la selección, la entrada pendiente y el contador de la frase. ACAA entrega los caracteres de la voz en la fuente 2 y los del título de la orden en la fuente 1.

| Momento | Resultado medido |
|---|---|
| Antes de 0129 | Ya hay tinta de Guybrush y máscara VGA. La orden anterior y los objetos siguen seleccionados. |
| 0129–0132 | `doSentence(STOP)` vacía la cola, detiene el controlador de órdenes y borra la entrada en 21DA. Con un controlador distinto de 2 se ejecuta además `stopScript(2)`. |
| 0134 | SC 11 copia Var[111] a Var[107]. A continuación pone a cero el primer objeto, el segundo y la preposición (108–110) y deja el último objeto bajo el cursor (180) en −1. |
| 0137 | SC 12 dibuja la línea de orden ya limpia. En la partida normal vuelve a «Ir a». En la sala 42 tras LS 205 vuelve a «Flotar». |
| 013A | SC 3 termina en el mismo ciclo. No ha disminuido el contador de la voz. |

Se han ensayado 384 combinaciones de 24 códigos de orden, argumento explícito o implícito, dos valores de la variable 357 y cuatro controladores. SC 1 asigna 2, las entradas de las salas 57 y 72 asignan 202, la 18 asigna 203 y la 21 asigna 205. A velocidad normal y con los pies en (170,129), los contadores iniciales de la voz son 213 para el loro, 126 para Abrir, 114 para Empujar y Tirar, 153 para Mirar, 117 para Coger, 120 para el código 79 y 132 para la respuesta común.

La sonda verifica los bytes de las 64 llamadas literales a SC 3 y ejecuta la instrucción de cada una en una ranura auxiliar. Hay 40 llamadas sin argumentos, 13 con el código 79, tres con 8, una con 1, una con Local[1] y seis encadenamientos desde SC 2 con Local[0]. En las pruebas de las dos variables locales se proporcionan los valores 11 y 18.

**Variantes de SC 12.** El ensayo carga los nombres de OC 482 y 486 de la sala 37. Con dos objetos obtiene «Dar tirador de soga a puerta» y «Usar tirador de soga con puerta». Con uno obtiene «Abrir puerta» y sin ellos «Ir a». La tinta de la orden es la 3 y se repinta en 4 si Var[357] vale 1. El verbo 100, preparado como control, deja la línea vacía y termina antes del repintado. [Órdenes](ordenes.md) explica el paso a 11 o 12 cuando la orden se envía.

**Discrepancia corregida.** El intérprete descarta la entrada anterior al rechazo y acepta la siguiente con el mensaje todavía visible. En ocho rechazos distintos la rutina A8C0 dirige a SC 4 el clic en Mirar (104,165), las teclas O y W y un clic en (15,15). Los 32 eventos conservan el contador de voz. El último alcanza la orden de marcha en 047B.

Isla Engine consumía el primer clic para cerrar la página y bloqueaba las teclas. [Las respuestas de SC 3](../game/dialogues/respuestas.hpp) admiten ahora nuevas órdenes hasta que vence el contador o se imprime otra frase. Se mantiene la espera en el resto de conversaciones y en el aviso de oscuridad de SC 2. El guardado exige que la frase haya terminado.

## Pruebas del motor

- [`prueba_pueblo`](../tests/pueblo.cpp) comprueba las dos combinaciones de cacerola y monedas en ambos modos de inventario y los doce verbos del loro sobre el túnel y el tirador. [La prueba de órdenes](../tests/ruta_comercio.hpp) selecciona Mirar y Abrir durante el rechazo de la puerta 592, verifica que el reloj no salta, que un mensaje posterior sustituye al anterior y que se puede guardar y cargar al terminar. Comprueba el título de la orden en el santuario, el acantilado y las literas.
- [`prueba_debug`](../tests/debug.cpp) intenta coger el racimo 272, cambia de verbo durante la respuesta y lo examina sin adelantar la frase manualmente.
- En la Web del puerto 8138, [`python -B tests/recogida_melee.py`](../tests/recogida_melee.py) verifica simultáneamente los píxeles de la voz y los títulos Mirar y Abrir en tres órdenes. Comprueba el inventario tras guardar y cargar y espera a que el aviso de carga deje de tapar la primera fila cuando Guybrush está en el altillo.
- [`python -B tests/meathook.py`](../tests/meathook.py) comprueba el rechazo sobre el túnel, el panel del loro y el guardado. [`python -B tests/llave.py`](../tests/llave.py) coteja el título de Mirar antes y durante el rechazo al intentar usar la calavera en la oreja de la sala 69. En la primera corrección ya se aceptaba el toque, pero al hablar desaparecían los 56 píxeles de la orden. En la Web 1.3.1 ya coinciden los 56 con la línea en reposo y se conserva la tinta de la voz. La prueba genera `build/debug-llave-mirar.png`.

**Límite.** Son despachos con entradas preparadas. La consulta del teclado de DOS devuelve que no hay teclas anteriores en la cola. Las posiciones, los objetos y las ranuras se fijan para aislar las instrucciones. No se reproducen los recorridos que llevan a cada una de las 64 llamadas, la posición física del ratón entre dos ciclos ni la animación posterior a la orden de marcha. El ensayo tampoco equipara a SC 3 las respuestas escritas en guiones locales.
