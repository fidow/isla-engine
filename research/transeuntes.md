# Transeúntes de las calles baja y alta

[Rutas, vestidos, azar y restauración en ambas calles](fidelidad/mirador.md#29-y-165--transeúntes-salidas-y-objetos).

Los [listados de la edición VGA española](cobertura.csv) identifican cada bloque por su archivo y su número. Los desplazamientos de esta página están en hexadecimal. Los identificadores de actor, objeto y color están en decimal.

## Orden de dibujo

B83E–B867 recorre los actores 1 a 12 y recoge en 5018 los identificadores de los que están en la sala indicada por 4F78. B872–B8B4 compara las coordenadas Y con signo en 3D8E y recorre todas las parejas. Si la primera Y es menor que la segunda, intercambia los números de actor. La lista resultante se dibuja de atrás hacia delante. B8BA–B8CE omite los actores sin traje al dibujar, después de la ordenación.

La secuencia de intercambios importa al coincidir dos alturas. Con Guybrush y el actor 4 en Y 132, se dibuja primero Guybrush. Si se añade el tendero en Y 134, el orden pasa a 4, 1, 11. El [motor](../engine/graphics/actor_order.hpp) reproduce ambos casos.

| Actor | Procedencia |
| --- | --- |
| 1 | Protagonista |
| 2 y 10 | Rata y grupo de piratas en EN 35, 005B–00A2 |
| 3 | Vendedor en LS 200 de la sala 35, 0032–0035 |
| 4 a 8 | Transeúntes de SC 47, 0009–004D |
| 8 | Encargado del arco en EN 34, 00B9–00D3, cuando ya no circulan transeúntes |
| 11 | Tendero de SC 64, 0282–02DE |

La [sonda de ordenación](orden_actores.py) ejecuta la rutina original con las 4.096 combinaciones de presencia, 2.187 combinaciones de alturas para siete actores y 208 alturas del protagonista junto al tendero y un transeúnte. Compara 40.509 posiciones en 6.491 escenas. Tras compilar las pruebas de Windows se puede repetir desde la raíz con Python y Unicorn.

```powershell
python -B research/orden_actores.py build/isla-windows-x64/Release/prueba_orden_actores.exe
```

**Orden comparado y límite de la escena.** En B83E el filtro de traje se aplica después de ordenar. Una presencia sin traje puede cambiar un empate. Con 1 y 4 en Y 132, añadir 11 en Y 134 cambia el orden de (1,4) a (4,1,11). Al omitir el último actor en el dibujo se conserva el nuevo orden (4,1). [La prueba de orden](../tests/orden_actores.cpp) comprueba ambas listas. [Costa](../tests/costa.cpp) fuerza el cruce en el muelle y compara los píxeles superpuestos en Y 132, 136 y 140 con los colores de cada personaje por separado. Estas pruebas introducen las ranuras presentes. No registran una partida completa que demuestre que un actor sin traje ocupa la sala justo en uno de esos empates.

## El muelle y la precarga de recursos

Al llegar a la sala 33 desde la 38, la 96 o la 83 con menos de tres pruebas superadas, EN (001E–0046) inicia LS 203. Este bloque (0000–0036) reserva y carga el traje 18 y los guiones 46, 50–54, 47 y 48. La precarga no pone en marcha a los transeúntes. En el motor propio los recursos se incorporan al compilar.

LS 200 de la sala 33 sortea el sentido de un recorrido entre la puerta 437 y la salida 436. Si la puerta está cerrada, SC 25 y 26 la abren y cierran con la pareja de objetos 437 y 322. SC 47 en 0035 inicia el guion indicado por la variable 192 para cada actor libre del 4 al 8. La [búsqueda de llamadas](muelle.md#qué-puede-activar-ese-recorrido) localizó los arranques de SC 47 en 34 y 35. El valor 200 en 34 remite al guion local de esa calle. LS 203 de 33 solo precarga recursos. La llamada en partida queda sin confirmar por falta de un origen en la sala 33. Los [dos recorridos de F8](fidelidad/mirador.md#29-y-165--transeúntes-salidas-y-objetos) coinciden con la marcha original en 49 y 51 ciclos.

## Activación y retirada

Los guiones globales SC 46–48 y SC 50–52 se conservan en el archivo de la sala 33. Aquí se estudia su uso en **la calle baja, sala 35**, y **la calle alta, sala 34**. Esta correspondencia no acredita peatones en el muelle.

En la sala 35, EN (00E9–00FF) comprueba que falten pruebas por superar y que la velocidad de máquina sea mayor que cero. Inicia LS 209, asigna el valor 208 a la variable 192 y llama a SC 47 con los parámetros 10 y 6. LS 209 queda separado del recorrido.

SC 47 (0000–004D) se detiene si ya hay tres pruebas superadas. Recorre los actores del 4 al 8 en orden circular. Antes de comprobar cada actor espera `(10 + aleatorio(0…6)) × 60` unidades del guion. Si el actor está libre, llama a SC 46 y después al guion indicado por la variable 192, que en esta calle es LS 208. Si está ocupado, pasa al siguiente turno. EX (001D–0026) detiene SC 47 y llama a SC 48 antes de completar las pruebas. SC 48 retira los cinco actores de la sala.

## El ciudadano de la calle baja

El vendedor del mapa es el actor 3 y tiene un ciclo propio. En la sala 35, EN (0053–0058) inicia LS 200 si el bit 453 está apagado. LS 200 le asigna el traje 14 y el nombre «Ciudadano de Mêlée», lo coloca en (323,117) e inicia LS 201 en 0041. Las marcas de su conversación y de la compra del mapa cambian las preguntas y respuestas de [los piratas de la calle baja](piratas.md).

LS 201 espera entre 800 y 1000 unidades, elegidas mediante `800 + getRandomNr(200)`. En 000C–0022 descarta el intento si está activo el diálogo del mapa (LS 218), la coordenada horizontal de la cámara es menor o igual que 180 o la cámara cambia de posición entre dos fotogramas. Cada descarte vuelve a sortear la espera.

En 0029 activa la animación 9 y espera a que termine el mensaje en curso. En 002E–0039 muestra «¡Braaak!» con el color 10 en (472 − X de cámara, 70). El texto usa el canal 255 en vez del color de diálogo 12 del ciudadano. [La sonda de comercio](fuentes_comercio.py) verifica la fuente 2, el centrado y el color. El contador al imprimir es de 84 unidades. Tras diez pausas de un fotograma vuelve al sorteo. [La prueba del motor](../tests/pueblo.cpp) contrasta la colocación del texto durante la llamada y [Chromium](../tests/transeuntes.py) lee la frase sobre el fondo de la calle.

[Town](../game/rooms/pueblo.hpp) usa un generador independiente y esperas de 402 a 501 pasos según [el reloj](../engine/core/script_clock.hpp). La cámara del motor mide el borde izquierdo. Al descontar 160 del centro, la condición pasa a `camera > 20` y [Coast](../game/rooms/costa.hpp) sitúa el texto en (312 − cámara, 70). Tras un ciclo de cámara inmóvil activa la pose 9, espera a que termine el mensaje en curso y continúa el guion diez ciclos después.

**Corregido y comparado.** [La sonda de los discos](fuentes_muelle.py) ejecuta la llamada con centro de cámara en 320, sus diez cesiones y el siguiente sorteo. A nivel 6, al volver a 0000 aún quedan 24 unidades de contador. La rutina A2CC mantiene los 376 píxeles VGA en (152,70) hasta agotarse el contador en el ciclo 14. [Pueblo](../tests/pueblo.cpp) comprueba por separado los 30 pasos de la pose y los 42 del texto, además del descarte al mover la cámara o hablar con el vendedor. El instante exacto del sorteo dentro de una partida con otros consumidores de azar no se obtiene del contador aislado.

## Los caniches vistos desde la calle alta

En la sala 34, OC 968 contiene una sola acción, «Ir a» (verbo 10 en SC 22 de la sala 10, 0052). En 0030 reenvía esa acción al objeto 440 de la mansión. OC 440 en 0031 traslada al protagonista a la sala 36 por el objeto 474. El encuentro con los caniches y la entrega de [carne condimentada](estofado.md) pertenecen al objeto 475 del jardín. La [prueba de comida y aviso](fidelidad/pueblo.md#mansión-y-caniches) contrasta las cuatro acciones del traje, el estado de 476 y el reenvío del clic por LS 203.

**Selección corregida y comparada.** El directorio inicial 0O de 968 contiene `00 00 80`. Antes de entrar al jardín, la clase 24 oculta el nombre de los caniches y se selecciona la mansión 440. EN de la sala 36 en 000D **quita** esa clase. En 0014 consulta el bit 15 y salta a 0038 si siguen despiertos o continúa en 0019 para cambiar el nombre del grupo 475 si duermen. El objeto 968 de la calle conserva su nombre y queda activo en ambos regresos. [La sonda](caniches_calle.py) ejecuta ambas órdenes y traslada las clases a la sala cargada por separado. `findObject` y los clics del [motor](../tests/pueblo.cpp) coinciden en los 77 cuadros de la mansión para cada estado, 231 selecciones. Los cuadros que activan 968 son 0, 6 y 6. Para repetirlo, ejecutar `python -B research/caniches_calle.py build/isla-windows-x64/Release/prueba_pueblo.exe` con la copia local y el binario actualizado.

**Guardado y retorno.** [Coast](../game/rooms/costa.hpp) distingue la primera visita de la comida. Tanto 440 como 968 llevan al jardín. [La partida](../game/partida.hpp) conserva la visita en `@DOGS` cuando los caniches siguen despiertos y Guybrush está fuera. Se mantiene la versión 23. Los registros anteriores dentro del jardín o con los caniches dormidos ya acreditan la visita. Fuera del jardín con los caniches despiertos, el formato anterior no distinguía el primer paso de una visita previa. En ese caso se usa la selección inicial hasta que se vuelva a entrar. El acceso sigue funcionando en ambos casos.

## Trayectos de la calle baja

LS 208 elige un origen entre 453 y 458 y un destino entre 452 y 458. Repite el sorteo del destino si ambos coinciden y después incrementa en uno los números mayores que 456 (0000–0034). Así evita el reloj 457 y permite que la puerta 452 sea solo un destino. Las puertas 453–456 sirven en ambos sentidos, al igual que los dos pasos 458 y 459.

Las entradas por puertas usan los guiones 25 y 26 para abrir y cerrar (0040–0052). A mitad del recorrido se ordena caminar hasta el objeto de destino y se espera al actor (0085–008A). En una salida por puerta se retira al actor antes de cerrarla (0095–00A2). Para los dos pasos, LS 208 delega en los siguientes guiones locales.

| Objeto y sentido | Guion | Posición y escala en el listado |
| --- | --- | --- |
| 458, entrada | LS 202, 0014–0078 | Aparece en (460,108) con escala 18. Avanza hasta (437,108) aumentando la escala de cuatro en cuatro. |
| 459, entrada | LS 203, 0018–008A | Aparece en (155,72), camina hasta (160,72) y baja hasta (160,88). La escala de la bajada empieza en 21 y aumenta de cuatro en cuatro. |
| 458, salida | LS 204, 0014–005B | Parte de la X del actor, fija Y en 108 y llega a X 460. La escala empieza en 110 y baja de cuatro en cuatro. |
| 459, salida | LS 205, 001B–006B | Sube por X 160 hasta Y 72 desde la escala 85. Después fija la escala en 18 y camina a (155,72). |

Estos cuatro guiones admiten el identificador de un actor o, en su ausencia, el del protagonista. La correspondencia de los peatones no implica que todos los desplazamientos del protagonista usen ya las mismas fases.

## Trayectos de la calle alta

En la sala 34, EN (004F–0069) carga seis coordenadas X en las variables 163–168 y seis coordenadas Y en 169–174. Después asigna 200 a la variable 192. En la rama de entrada habitual, 0084–0092 comprueba que falten pruebas y que la velocidad de máquina sea positiva antes de iniciar SC 47 con los parámetros 6 y 3. La espera entre turnos es de 6 a 9 segundos. EX (0000–000C) detiene SC 47, solicita a SC 48 la retirada de los actores y restablece la velocidad del protagonista.

| Índice | Posición | Particularidad |
| --- | --- | --- |
| 0 | (376,110) | Acceso occidental |
| 1 | (584,74) | Excluido mientras se ejecuta LS 203 |
| 2 | (771,130) | Extremo oriental |
| 3 | (463,79) | Entrada de la cárcel |
| 4 | (544,101) | Puerta de la iglesia, objetos 447 y 819 |
| 5 | (671,120) | Puerta de la tienda, objetos 446 y 401 |

LS 200 sortea el origen en 0000–0014 y el destino en 006E–0089. Descarta los destinos iguales al origen. En ambos sorteos consulta si LS 203, la llamada desde el callejón, está activo. Mientras dura la llamada excluye el índice 1. Usa la pareja de coordenadas del origen en 003F y la del destino en 008C. En 0097 espera a que el actor llegue.

Los índices 4 y 5 tienen una apertura y un cierre a cada extremo de la ruta. Los tramos 0017–0065 y 009B–00DE de LS 200 llaman a SC 25 y SC 26 con dos objetos. Se intercalan dos cesiones antes y dos después de colocar o retirar al actor. El motor representa el paso de cada peatón mediante la imagen de la puerta, conservando el estado lógico de las puertas del jugador.

La entrada desde la sala 36 es especial. EN (006E–007B) fija la cámara y omite la llamada inicial a SC 47. El objeto 444 (0023–0037) inicia el tránsito al avanzar hacia el pueblo y el 445 (0039) lo detiene en el trayecto inverso. El [recorrido del arco](arco.md) coordina el desplazamiento del personaje y la cámara.

## Traje 18 y colores

SC 46 (0000–0052) elige una de cinco variantes. Multiplica el índice por cinco y suma de 1 a 5 para obtener las animaciones de inicio, marcha, reposo y las dos poses de diálogo. Guarda la de marcha en la variable 360 más el número del actor. El guion asigna una velocidad de (8,2) en la sala 35. El caso especial de (12,4) es para la sala 34.

| Bloque | Selección original |
| --- | --- |
| SC 50, 0000–007B | Índice 14 del traje. Los resultados 0–4 usan 240, 5–9 usan 226 y 10–14 usan, respectivamente, 236, 210, 245, 240 y 255. |
| SC 52, 0000–0060 | Los índices 9, 10 y 8 reciben una de cuatro ternas, en ese orden. Las combinaciones son (244,245,246), (235,236,238), (230,232,231) y (252,253,254). |
| SC 51, 0000–001C | Los índices 13 y 6 comparten un color entre 224 y 240. El índice 5 recibe 246. SC 46 (0097–00A5) omite esta llamada para la variante de base cero y le asigna 255 al índice 13. |

Las otras dos llamadas de vestuario de SC 46 son SC 53 y SC 54. Ambos listados solo contienen la instrucción de terminación. No se contabilizan como lógica nueva.

## Alcance en el motor

[FootTraffic](../game/rooms/transeuntes.hpp) mantiene cinco actores. [Coast](../game/rooms/costa.hpp) activa el ciclo en las dos calles antes de superar las tres pruebas y lo reinicia al abandonar la sala. El motor calcula esperas de 303 a 483 pasos en la calle baja y de 183 a 273 en la alta, a 30 Hz, y usa un generador independiente. [El vestuario](../game/rooms/vestuario.hpp) copia la paleta por actor y selecciona sus animaciones sin alterar el traje compartido. El [guardado](../game/partida.hpp) conserva los registros del sorteo y el estado de cada tránsito.

En la calle alta, el motor determina el sector inicial al entrar o cargar la partida. El sector occidental corresponde a X menor que 320. Cruzar hacia el jardín desactiva los transeúntes y regresar al pueblo permite reanudar el ciclo si quedan pruebas pendientes. Para excluir el índice 1 se consulta si falta el encuentro del callejón (`!encounter.met`). No se simula la consulta de guiones activos. Cuando cambia esa condición se reinicia el ciclo. Los peatones avanzan con límites por ciclo de (12,4) en la calle alta y (8,2) en la baja.

Se comprobaron los registros y la cadencia de 600 apariciones, 66 rutas y el reinicio del tránsito tras las conversaciones de LS 216 y 218. Se fijó la velocidad normal de máquina y se aisló el generador del tráfico. El control de las puertas se basa en las fases del recorrido. No demuestra equivalencia general con SC 25 y SC 26 ni que los transeúntes mantengan diálogos. Las rutas del protagonista en [pueblo.hpp](../game/rooms/pueblo.hpp) y el regreso durante la [boda](../game/cinematics/boda.hpp) se estudian aparte.
