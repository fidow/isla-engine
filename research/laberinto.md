# Composición del laberinto de la sala 39

Ejecuta `python research/laberinto.py` para regenerar `research/laberinto.json` a partir de los guiones ya extraídos. El fichero de investigación describe capas, posiciones en píxeles, zonas transitables y puntos de entrada. El juego utiliza las variantes editables de game/rooms/laberinto.json. La generación de recursos lee ese archivo y las imágenes sin necesitar las fuentes DOS.

## Entrada

OC732 de la sala 65 distingue el paso directo a la sala 70, con el bit 383 activo, del acceso a la sala 39. EN de la sala 39 elige un grupo distinto al anterior (variable 263) y reinicia las variables 163, 166, 167 y 169. LS200 compone el lado izquierdo y LS201 el derecho. Cada guion evita repetir su variante anterior.

| Grupo | Izquierda | Derecha | Pares | Pares sin cueva móvil |
| --- | --- | --- | --- | --- |
| 0 | 1–3 | 11–12 | 6 | 0 |
| 1 | 4–8 | 13–16 | 20 | 6 |
| 2 | 9–10 | 17–18 | 4 | 0 |

Las posiciones de las capas se convierten de unidades de 8 píxeles. LS200 bloquea inicialmente las cajas 4 a 35. LS201 bloquea la 2 y las 36 a 60. Cada variante habilita las cajas de su lista. El juego original recalcula las conexiones tras componer la sala. El extractor comprueba las dimensiones, los límites de cada mitad y los índices de caja. El motor recalcula las conexiones a partir de las cajas activas. tests/debug.cpp comprueba la accesibilidad de las entradas y simula recorridos guiados.

LS204 vuelve a generar la sala mediante SC106 si no aparece ningún objeto de 507 a 510. En las otras 24 combinaciones se sortea entre las cuevas móviles disponibles y la 538 fija. El campo starts contiene los puntos de llegada calculados a partir de la colocación de cada cueva y el desplazamiento del objeto. La selección de la entrada se guarda en la variable 265.

## Decisión de salida

LS206 elige la indicación de la cabeza del navegante (variable 163). Contempla las cuevas y las zonas de cruce 905 y 906. LS205 contrasta la salida con la indicación cuando está activo el bit 426. Un acierto incrementa la variable 264. El sexto conduce a la sala 70 por el objeto 745. Volver por la entrada lleva al pasillo por el objeto 732. Una salida incorrecta distinta de la entrada reduce el progreso hasta un mínimo de cero y regenera el escenario. La selección del motor da prioridad a una cueva alcanzable del lado visible y, en su defecto, a un paso que conecte ambos lados. Esta prioridad aproxima el sorteo original. La dirección del navegante se calcula a partir de la próxima etapa de la ruta.

## Integración y límites del hito 39

La entrega de 860 (folleto II) a los habitantes del poblado activa [SC 101](favor-aldea.md#entrega-del-navegante-en-0619) y añade el objeto 311 al final de la escena. Esta versión permite dar el folleto tras el intercambio con Herman. El encuentro se documenta en el [favor del poblado](favor-aldea.md) y la negociación posterior en [el collar](collar.md). El traje 92 aplica las poses de SC109. Las indicaciones de OC311 se consultan desde el inventario. La marca adicional de destino pertenece al menú de depuración.

El bloque MAZE guarda la posesión y uso del navegante, semilla, variantes, mitad visible, entrada, objetivo y aciertos. La cámara sigue al personaje cuando rebasa el límite de la zona de paso. Al llegar a la sala 70 se animan los objetos 908 a 919 y OC745 devuelve al pasillo. La visita al barco y la vuelta se describen en los informes posteriores. La lógica principal está en game/puzzles/laberinto.hpp.

El banco de pruebas recorre todas las parejas iniciales, comprueba los 58 puntos de entrada y ejecuta 48 trayectos con seis aciertos y regreso. tests/laberinto.py comprueba el intercambio, la entrada, el cambio de mitad y la carga desde el navegador.

## Pasos entre mitades

OC 905 y OC 906 cubren respectivamente las franjas superior e inferior del centro. Ir a usa las coordenadas del cursor en el mundo y los otros verbos terminan en 0023. No hay un acercamiento previo al centro del objeto. La referencia de cada zona se conserva para orientar al navegante.

En LS 202, desde la izquierda el personaje debe superar X 304. Desde la derecha tiene que bajar de X 336. Cuando se cumple la condición, la cámara se desplaza y el personaje camina hasta X 336 o X 304 conservando su altura en la medida en que lo permite el suelo. LS 203 espera al final de ambos movimientos antes de cambiar la pieza que queda fuera de pantalla. El motor calcula el cruce al caminar sobre los objetos 905 y 906.

La combinación de las piezas 9 y 17 muestra por qué la guía debe comprobar la altura de la unión. A Y 117, la zona 30 termina en X 262 y la zona 39 comienza en X 378. El borde central solo es transitable a Y 53 por las zonas 28 y 40. Proyectar el destino X 304 sobre X 262 permitía encontrar una ruta larga por la planta superior, aunque el clic en X 323 llevaba a X 378 sin cruzar. La guía comprueba ahora que la proyección en X 320 siga en X 320 y esté a un máximo de 14 píxeles de la altura indicada. Queda comparar la duración del desplazamiento de 20 pasos, los umbrales tras reajustar la posición y las rutas iniciadas fuera de ambas zonas.

## Colores y regreso

En la sala 65, EN 0064–006A inicia SC171, SC169 y LS204. El guion SC169 asigna los índices 3, 2 y 10 en tres fases de dos esperas cada una. LS204 arranca SC170 cuando el centro de cámara supera 304 y lo detiene por debajo de 304. Justo en 304 mantiene el estado anterior, salvo al entrar, cuando ya arranca el ciclo. SC170 cambia los índices 1, 9 y 11 tras cada espera. En 39, EN 0072–0078 inicia ambos ciclos sin consultar la cámara. EX de 39 y 65 detiene los dos y restablece los colores. La implementación conserva la paleta fuente, usa una copia durante el dibujo y la descarta al terminar cada fotograma.

Los PNG de fondos 0039 y 0065 no usan los índices de 1 a 15. El efecto de estos cambios sobre los fondos es nulo en los PNG actuales. La equivalencia de un paso de simulación con una espera de los guiones es aproximada. La fase visual se reinicia al cargar. Se debe comparar con una captura de la edición VGA antes de concluir que las luces son idénticas.

SC171 cambia los verbos y la frase a 4, el inventario a 4 y 12 y la paginación a 12 y 6. SC172 restaura los colores al subir por LS201. El juego recupera la interfaz habitual fuera de esas salas, que conserva su distribución y sus colores propios. El acantilado también llama a SC171 en EN 0044. Las pruebas web comprueban los colores de la interfaz en los fotogramas de la bajada, el cruce y la salida.

OC732 0021–0031 consulta el bit 383. En la sala 25, SC103 0572–0597 cambia el nombre del objeto 783 y pone ese bit al entregar la botella. En el motor esta condición es RootReturn::bottle. La prueba de tests/debug.cpp pulsa la misma cueva con y sin botella. La segunda variante del estado se prepara en memoria para aislar la condición y no demuestra un recorrido completo.

## Detalles examinables (0.59.0)

`python research/detalles_laberinto.py --check` comprueba [el inventario de reacciones](detalles-laberinto.json) a partir de los listados de 39 y las posiciones de LS200 y LS201. Son quince objetos en veintiuna posiciones. El motor utiliza las posiciones de las capas de game/rooms/laberinto.json y el texto de game/dialogues/playa.json. No carga los listados ni el inventario de investigación.

- El verbo preferido 90 asigna 9 (Mirar). El verbo 10 (Ir a) termina sin texto. Las setas 545 y 546 tienen respuestas propias. Los demás llaman a LS210 con su identidad. Se deben mantener separados los objetos que comparten nombre.
- LS210 0000–000C solo aumenta la variable 290 si cambia la identidad frente a la variable 169. EN 0034 borra la última identidad, pero no el contador. Al alternar dos objetos avanza la secuencia. Repetir el último conserva la respuesta. Las setas no intervienen en el contador.
- LS210 0214 y 0237 comprueban el valor 18. El salto de 0234 va al final, de modo que 023E es inaccesible. A partir de 26 se repite 038F. No convertir la segunda respuesta 18 en la 19.
- La clase 10 se activa con 138 en cuatro posiciones (526 en 7, 528 en 5, 529 en 16 y 531 en 11). SC2 de la sala de archivo 10, 02BF–02D3, usa la posición pulsada en esos casos. En los demás, 02D9–0314 camina al objeto y comprueba la distancia 16. SC33 0033–004F también distingue ambas formas de andar. La propiedad corresponde a la posición, no solo al identificador del objeto.
- Las puertas y estos detalles necesitan listas distintas. Los detalles no deben entrar en el sorteo de puertas ni en la indicación del navegante. El destino parte de la posición editada de la capa. El bloque opcional DETAILS guarda el contador y la identidad después de MAZE. El contador se limita a 26 porque todas las respuestas posteriores son iguales. Se aproxima la distancia de SC2 mediante distancia euclídea en píxeles. Queda comparar las zonas de alcance con la edición original.
