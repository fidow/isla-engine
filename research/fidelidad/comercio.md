# Tienda, puente, astillero y casa de Meathook

Las referencias de línea corresponden al ROADMAP anterior a esta revisión. Las comparaciones directas de [comercio.py](../comercio.py) ejecutan fragmentos del intérprete y los bloques de la copia local en memoria. La [sonda de objetos](../seleccion_dos.py) carga las habitaciones con la rutina original y consulta la selección de objetos. La comparación de guiones usa los listados y operandos extraídos. Las pruebas funcionales de [pueblo.cpp](../../tests/pueblo.cpp) y [ruta_comercio.hpp](../../tests/ruta_comercio.hpp) solo necesitan el juego editable.

Un ciclo corresponde a tres pasos nominales de 30 Hz con seis unidades de reloj. Las esperas variables continúan cuando el contador baja de cero. Las mediciones separan los ciclos de guion de la duración real al presentar imágenes y reproducir sonido en un equipo concreto.

## Reproducción

Desde la raíz, sustituir las rutas de los dos ejecutables por las del equipo. La aplicación y la prueba nativa no leen la carpeta del original. Las sondas de Python requieren la copia local en `MONKEY`, los listados de `src/salas` y las dependencias de investigación, incluido Unicorn. El ejecutable de seguimiento se compila como se indica en [cámara](../camara_actor.md#reproducción).

```powershell
build/isla-windows-x64/Release/prueba_pueblo.exe
python -B research/comercio.py build/isla-windows-x64/Release/prueba_pueblo.exe
python -B research/camara_actor.py --anchas build/seguimiento.exe
python -B research/tienda.py --check
python -B research/seguimiento.py
python -B research/carla.py --check
python -B research/puente.py --check
python -B research/meathook.py
python -B research/escape_meathook.py
python -B research/stan.py
python -B research/astillero_luces.py
python -B research/zarpar.py
python -B research/preposiciones.py
```

Para conservar la salida independiente del motor se puede ejecutar `prueba_pueblo.exe --comercio > comercio.txt`. La sonda obtiene esa misma salida en memoria y falla en la primera diferencia. Las pruebas que adelantan diálogos con clics miden el orden de las operaciones y las esperas que permanecen tras omitir el texto.

Como prueba funcional web, con Chromium de Playwright y el juego servido en `http://127.0.0.1:8138/`, ejecutar también los tres recorridos siguientes.

```powershell
python -B tests/tendero.py
python -B tests/campanilla.py
python -B tests/puente.py
```

En la compilación web comprobada, el cruce del arco conserva los 84 píxeles cotejados del tendero. La campanilla cubre la primera llamada y la vuelta tras el recado. La prueba reconoce los 633 píxeles del comentario 5 antes y después de recargar. En una ejecución el texto reanudó con 37 de los 42 pasos guardados y la espera siguiente bajó de 543 a 538 en esos mismos cinco pasos. El recorrido del puente detectó aparición y retirada del aviso, el consumo del arenque, la llegada al gimnasio, las dos cartelas, sonido y restauración de la partida. Son pruebas del motor web y sus recursos. Las comparaciones directas de la copia histórica se detallan aparte a continuación.

## 89 y 151 · Casa de Meathook

| Comprobación | Estado y evidencia |
|---|---|
| Persecución tras el insulto | **Corregida y probada.** En SC 60, 17CA–17EC, la última frase coincide con la carrera de Meathook desde (155,129) hasta (145,129). Las órdenes hacia 477 salen en los pasos 9 y 15. `check_house` compara posición y mirada cada ciclo con la rutina de marcha. Cuando Guybrush alcanza (94,109) en el paso 42, Meathook está en (99,112). Se abre la puerta y la salida se produce un ciclo después. Antes ambos iniciaban a la vez el mismo recorrido al terminar el texto. |
| Cámara de LS 201 y SC 49 | **Corregida y probada.** Se ejecutan las dos condiciones originales y la rutina 1570 para las 480 abscisas de la sala en cada rama. Con borde 160, en X 240 queda quieta y en 239 retrocede a 152. El juego usaba un umbral aproximado. Coinciden las 960 decisiones de disparo y borde. |
| Acceso manual a 477 | **Comparado en los dos estados habituales.** `findObject` devuelve 477 en sus 48 celdas, tanto abierto como cerrado. Su extremo derecho es X 111. Queda fuera de la vista cuando se cede el control, incluso en la primera franja de retroceso en que se inicia LS 207. Al entrar y al despedirse el guion controla a los actores. El ensayo funcional de los verbos de 477 parte de un estado de prueba con la puerta al alcance. No se halló un intervalo jugable para activarlos en los dos casos medidos. |
| Retirada y despedida | **Corregidas y probadas.** [Guiones y prueba de salida](../meathook.md). LS 207 abre durante dos ciclos y LS 205 espera 33 pasos para el regreso del anfitrión. La primera frase final espera a Meathook y a la cámara. Guybrush aún puede caminar y su réplica espera a que llegue. La prueba nativa comprueba esos estados, el cierre exterior, las doce acciones y la vuelta por el cable. |

**Límite.** Se reproducen las órdenes y la marcha con coordenadas de entrada controladas. No se capturó una partida continua con la entrada del ratón entre instrucciones del intérprete. La sonda permite concluir sobre visibilidad y disparo de LS 207 en las dos ramas estudiadas. No confirma el aspecto de cada botón pulsado en una pantalla original ni la superposición exacta del texto durante la carrera.

## 113 · Tienda

| Comprobación | Estado y evidencia |
|---|---|
| Ausencias al entrar | **Coincidente con generadores igualados.** EN 30, 00A1, da las mismas 5 ausencias en 40 visitas desde la semilla de prueba 7919. `check_visits` escribe en ambos registros del intérprete el estado expandido de cada visita. [tienda.py](../tienda.py) comprueba por separado la ausencia forzada durante SC 64. |
| Saludo, campanilla y primeras órdenes | **Corregidos y probados.** LS 200 espera 33 pasos. LS 207 incorpora al tendero en el paso 33 y permite la intervención en el 51. El saludo iniciado se conserva al pedir conversación. Se comprueba también el caso de pedirla durante la espera, la interrupción del seguimiento y la omisión de texto. Las esperas se miden con el reloj original. El solapamiento de clics se prueba en C++. |
| Vuelta al mostrador | **Corregida y probada.** LS 207 tarda 30 ciclos de marcha y un giro desde (80,126). Para LS 204, `check_shop` compara los tres tramos del tendero de 15, 11 y 4 ciclos, el giro y los 21 del comprador. En la prueba se adelanta el reproche en el paso 46. El tendero puede reclamar al llegar y el menú espera al comprador hasta el paso 109. |
| Comentarios al curiosear | **Corregidos y probados.** LS 212 espera 453 pasos y después entre 303 y 603 en incrementos de 30. La sonda ejecuta las escrituras originales de los bits 324, 98 y 99 y compara 40 elecciones para cada una de las ocho combinaciones. Coinciden los 320 índices de frase, los intervalos y el consumo de sorteos. |

**Límite.** La semilla de tienda se guarda por separado. Igualar los dos registros al inicio de cada sorteo acredita esa selección, pero no predice la sucesión de ausencias tras consumir aleatorios en otros guiones. Los clics que solapan el saludo se simulan en el motor porque la sonda de tiempos omite el tratamiento de entrada y la impresión de voz.

## 123 · Inventario de Stan

**Guiones contrastados y discrepancias corregidas con prueba.** [stan.py](../stan.py), [zarpar.py](../zarpar.py) y [preposiciones.py](../preposiciones.py) permiten revisar los textos, los verbos y la negociación. `checkStanObjects` prueba estas rutas mediante clics, con partidas preparadas del barco y de la isla.

| Objeto | Resultado y cobertura |
|---|---|
| Tarjeta 683 | SC 56 entrega hasta cinco copias y rechaza el sexto intento. Se conserva la cuenta al guardar. Usarla con la chimenea 329 consume todas tras la frase y los dos ciclos de gesto. Durante el gesto se impide guardar. Volver a Stan repone la tarjeta sin duplicar la brújula. |
| Brújula 800 | Se puede seleccionar en la sala 59 antes de recogerla. La clase 24 la retira después. Antes de zarpar apunta hacia Stan. OC 872 escribe 3 en Var[276] ya en el mapa y EN 83 inicia LS 200. Desde el barco y en la isla apunta hacia Mêlée. LS 203 de la aldea responde con tres intervenciones, de los actores 5, 4 y 5, y la conserva. |
| Folletos 859, 860 y 861 | Usar muestra directamente cada título en ambas etapas. En la aldea 859, 861 y la tarjeta obtienen la respuesta común. El 860 recibe otra antes de la promesa. Solo este último permite la entrega de la guía después de la promesa. |
| Coste de los extras | **Coincidencia directa para la primera negociación.** `check_extras` ejecuta 54 instrucciones de SC 56 desde 01C4 y las siete lecturas indexadas de 3199. El coste de las luces parte de cero en Var[208], seguido de seis rebajas de 450. La oferta pasa de 10.000 a 7.300. |

**Comparación directa y límite.** `check_gifts` ejecuta en SC 56 los dos umbrales de entrega con las seis cuentas de 0 a 5 y comprueba la puesta a cero en OC 329. Ejecuta OC 800 con tres valores de Var[276] y el bit 453 a cero. La ruta de OC 872 a EN 83 confirma la condición al zarpar. LS 200 y SC 119 no modifican esas variables. En LS 203 inyecta los cinco objetos en cada una de las dos ramas, antes y después de la promesa, y comprueba a qué respuesta o llamada conducen. No reproduce cada entrega en una partida histórica que conserve los contadores, las clases y todos los propietarios entre capítulos.

## 139 · Puente

**Corregido y probado.** [Secuencia y direcciones](../puente.md). `check_orders` ejecuta LS 202 con cinco pares de parámetros hasta la transferencia a SC 2. Usar con el repelente conserva el verbo en los dos órdenes. Con el arenque se convierte en Dar al duende. Usar el duende solo se resuelve como un ofrecimiento fallido. La inversión de los argumentos a nivel de guion no implica que la interfaz ofrezca siempre dos casillas.

`check_toll` ejecuta el temporizador de los 16 caracteres del aviso. Da 108 unidades, 18 ciclos y 54 pasos a velocidad normal. Los cuatro plazos de LS 203 miden 123, 153, 183 y 213 pasos. La prueba abre las áreas 1 y 2 y compara los 28 ciclos de marcha hasta el camino 636. Las acciones 8–14 de LS 205 duran 225 pasos. Las siete acciones y las dos anteriores suman 113 ciclos de muestra y 580 pares de capa e imagen del traje 20. Coinciden con las celdas entregadas al dibujante original. Los giros de salida ocupan 60 pasos.

**Límite.** La comparación se hace antes de pintar y omite la espera voluntaria de la voz entre las acciones 6 y 7. Se comprueban las capas activas, la orientación, el temporizador y la cadencia. No se dispone de una captura continua de los píxeles finales de la cara con la voz y el texto simultáneos.

## 143 · Seguimiento del tendero

**Corregido y probado.** [Ruta de SC 64](../seguimiento.md). `check_guide` compara la marcha original del actor con el caminante de Isla en las doce etapas, en el orden de la tabla de la nota. Son 10, 32, 185, 28, 10, 4, 7, 10, 9, 5, 40 y 103 ciclos. Coinciden las 443 posiciones y orientaciones, incluidos los cambios de dirección. Fuera del mapa se aplica velocidad (8,2) y en él (2,2). En 218, 215 y 217 se suman cuatro cesiones de retirada por escena, 12 pasos cada una. La prueba nativa guarda y reconstruye la marcha en curso, incluido el cartel. Las partidas anteriores sin la marca de ritmo terminan el tramo en su cadencia anterior.

**Visita y mapa corregidos con prueba.** `check_visit` coteja los 34 ciclos hasta el escondite y los 14 de la salida sin áreas de SC 121. El interior aparece en el paso 21 de la pausa y el saludo en el 27. Tras volver al exterior se acepta una orden del jugador mientras el tendero espera. En el paso 33 se ordena su salida, en el 66 se devuelve la cámara al protagonista y en el 75 llega a (475,83). Al abrir el mapa de baile, SC 120 carga la sala 63. EX de 34 corta entonces el tema de seguimiento. La prueba nativa coteja primera lectura y repetición desde 34 y 35. El cambio musical se verifica con los listados y el estado del motor.

**Límite.** La sonda toma las áreas activas y el desplazamiento de los objetos de las variantes editables del bosque. Para la variante 209 abre el paso entre las dos órdenes. No incluye en esos 443 ciclos la animación del cartel, las cargas de sala, el movimiento de cámara de la visita a Carla ni la música. Las ramas de SC 121 y el atajo tienen pruebas de estado separadas en [carla.py](../carla.py) y [seguimiento.py](../seguimiento.py).

## 149 · Cámara de las salas anchas

**Coincidencia directa del componente.** [camara_actor.py](../camara_actor.py) lee las anchuras de las cabeceras HD y ejecuta 1570 del intérprete en las 26 salas de más de 320 píxeles. Con los límites completos y ambos estados de seguimiento coinciden 1.508.928 combinaciones de sala, posición, encuadre y seguimiento. Se comprueba además la permanencia del borde los dos pasos posteriores.

**Límite.** El barrido inyecta la posición del actor y el encuadre. Los cortes de cámara, los límites que impone cada escena y las panorámicas dirigidas no se deducen de este ensayo. [El muelle y el claro](../camara_actor.md) y la casa de Meathook tienen controles separados. Para el cable, las posturas y las órdenes sonoras véanse [postes](../postes.md) y [controlador de audio](../audio_ad.md). El contraste acústico requiere la salida del mezclador y queda separado de la prueba de cámara.

## 159 · Astillero

| Comprobación | Estado y evidencia |
|---|---|
| ¿Quién inicia las luces de la puerta? | **Limitación concreta.** [astillero_luces.py](../astillero_luces.py) comprueba las llamadas directas, las cinco llamadas por variable y la instalación y retirada de controladores. Solo se encontraron los dos reinicios de LS 202, en 0034 y 0068, en la sala 59. Los arranques directos de otras salas no ejecutan este guion local. Falta una traza continua del despachador en todas las entradas a 59 para descartar un origen adicional. Se conserva el acceso por F8. Ambas ramas de espera sí se midieron en el intérprete y se corrigieron a 6, 9 y 12 pasos. |
| Banderines | **Corregidos y probados.** `check_flags` ejecuta 60 vueltas de LS 205, con centros de cámara a ambos lados de los umbrales. Se comparan las imágenes elegidas y el estado de los dos registros al terminar cada vuelta. Las decisiones duran tres pasos, 180 muestras en total. El motor antes sorteaba en cada paso. |
| Clics en barco y accesos | **Corregidos y probados.** El orden de los bloques de código rige la selección. Los accesos 681 y 680 y el barco 675 se solapaban en 28 casillas de 8 × 8 que seleccionaban otro objeto. Además, faltaba la casilla de la brújula. `check_selection` coteja las 1.440 casillas con la brújula y de nuevo tras recogerla. Las seis cesiones de cada cambio de nivel equivalen a 18 pasos. |
| Máquina de grog | **Corregida y probada.** Los tres ruidos escritos ocupan 9, 9 y 21 pasos, 39 en total. La cámara debe alcanzar la franja de destino antes del aviso sin monedas. El personaje se vuelve de espaldas a izquierda y a frente entre las dos páginas. La página en blanco al mirar carece de una espera posterior en el listado. |

**Límite.** El generador de banderines está aislado de los demás guiones. La sonda no mezcla sorteos de Stan con los de LS 205. La sonda de la máquina ejecuta la condición de espera de OC 671 con 321 centros posibles y el giro 246. Con destino 268, solo se puede continuar en la franja 264–271. La medición de sus ruidos omite el dibujo del texto. No se midió cuánto permanece visible una impresión en blanco al volver al despachador.

Los operandos y ejemplos de clic se detallan en [astillero](../astillero.md) y las vías de inicio revisadas en [luces](../astillero_luces.md).
