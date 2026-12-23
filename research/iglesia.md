# La carrera durante la ceremonia

[Medidas de la carrera, el giro y las dos marchas](fidelidad/finales.md#boda-vuelos-y-combate). La revisión distingue las comparaciones directas de las pruebas de juego y actualiza las estimaciones históricas de esta nota.

La sala 78 distingue la visita temprana de la boda. En [EN](../src/salas/DISK_0003/LE/LF_0078/RO/EN.sc), 0041 inicia las luces y 0044–004E comprueba la música. La rama de la ceremonia empieza en 0051 si el protagonista lleva el objeto 783. Solo entonces activa 973 y 974 y llama a LS 201.

## Cuándo cruza el actor

En [LS 201](../src/salas/DISK_0003/LE/LF_0078/RO/LS_0201.sc), 0036–0041 lleva al protagonista a (145,142) y lo gira hacia el altar. La lectura empieza en 004A. Al terminar el mensaje o saltarlo mediante la anulación de 0045, el guion llega a 00DE. En la rama de disco fijo, 00E8 inicia LS 203 antes de devolver el control en 00EB.

El recorrido avanza en paralelo con las cuatro respuestas de 0109, 0158, 01A1 y 01DB. LS 201 arranca [LS 202](../src/salas/DISK_0003/LE/LF_0078/RO/LS_0202.sc) en 0226. Su espera de 600 unidades equivale a diez segundos. Si se agota, asigna 124 a Var[193]. Una elección anterior detiene LS 202 en 022F. No hay una orden equivalente para interrumpir LS 203. El diálogo de 0231 y el paso al altar no dependen de que termine la carrera.

## Trayecto de LS 203

| Dirección en [LS 203](../src/salas/DISK_0003/LE/LF_0078/RO/LS_0203.sc) | Operación |
|---|---|
| 0000 | Inicializa al actor 7 con traje 105, velocidad (16,4) y pose de marcha 8. |
| 000B–000E | Lo sitúa en 78 junto a la salida derecha 820, en (341,143). |
| 0012–0016 | Lo envía a la salida izquierda 819, en (−25,143), y espera a que llegue. |
| 0019–001C | Lo retira a la sala 0 y termina el guion. |

Las cabeceras de [OC 820](../src/salas/DISK_0003/LE/LF_0078/RO/OC_0820.sc) y [OC 819](../src/salas/DISK_0003/LE/LF_0078/RO/OC_0819.sc) contienen los puntos de aproximación. Sus zonas de clic solo miden 24 × 144 píxeles. La carrera usa los puntos de aproximación sin ejecutar las salidas que devolverían al protagonista a la calle alta.

En [0078.json](../game/rooms/0078.json), el área 0 se extiende desde x = −25 hasta 345 entre y = 142 y 143. Los extremos de la carrera están fuera del encuadre pero dentro del área. La profundidad 1 corresponde a [la máscara de la iglesia](../assets/masks/0078-1.png). En y = 143 oculta los intervalos 10–62 y 257–309. El borde de la escena recorta el dibujo a partir de y = 144.

## Animación y evidencia

El [traje original 105](../src/salas/DISK_0002/LE/LF_0083/CO_0105) se encuentra en la sala de archivo 83. En esa sala, [LS 204](../src/salas/DISK_0002/LE/LF_0083/RO/LS_0204.sc) ya utiliza la pose 8 y la velocidad (16,4) para la retirada del mismo actor en 037F. LS 203 de 78 vuelve a inicializarlo. No comparte el estado del encuentro del muelle.

Para caminar a la izquierda, la pose 8 selecciona la acción 32 en [0105.json](../assets/animations/0105.json). La capa 0 repite las imágenes 30, 31, 32 y 33. Las capas 1 a 3 contienen únicamente controles de contador. La acción 8 corresponde a la marcha ordinaria de pose 2 y usa otra secuencia. Ni LS 203 ni la acción 32 disparan un efecto de sonido.

Se cotejaron las acciones 32 y 33 con la extracción de [vestuario.py](vestuario.py), así como los índices de color, dimensiones y desplazamientos de cada imagen en [0105.png](../assets/sprites/0105.png). Las imágenes 30 y 32 miden 16 × 21 píxeles, la 31 mide 34 × 20 y la 33 mide 34 × 21.

## Alcance del motor

En [boda.hpp](../game/cinematics/boda.hpp), ChurchExit comienza al terminar la lectura o al llegar directamente a la objeción. La marcha avanza incluso mientras se muestra una respuesta. El actor recorre 366 píxeles en 23 avances y se retira al terminar la orden. Al llegar a 819 deja de dibujarse y no se reinicia mientras se espera la elección. La escala interpolada a la altura 143 es 252 sobre 255.

[checkChurchExit](../tests/isla.cpp) comprueba el inicio, las cuatro opciones, el avance durante la objeción y el vencimiento del plazo. La [prueba del navegador](../tests/salida_iglesia.py) busca las imágenes en pantalla y comprueba el sentido del movimiento y la retirada. El motor reproduce la rama de disco fijo y cambia de imagen cada tres pasos. La ejecución aislada de la marcha y el traje 105 confirmó las imágenes y posiciones.

## Del pasillo al primer plano

[OC 447 de la calle alta](../src/salas/DISK_0003/LE/LF_0034/RO/OC_0447.sc) carga la sala 78 por 819 y ordena caminar a (145,142) en 0056 si la puerta está abierta. La salida de la calle, [EX de 34](../src/salas/DISK_0003/LE/LF_0034/RO/EX.sc), devuelve al protagonista la velocidad (8,2). LS 201 espera a que el protagonista alcance ese punto antes de comenzar la lectura.

Las órdenes de giro y de orientación se distinguen en los listados. Los cuatro sentidos se corresponden con izquierda, derecha, frente y espalda en [actor.hpp](../engine/animation/actor.hpp). La siguiente tabla recoge las órdenes usadas en esta transición.

| Bloque y posición | Actor | Orden | Resultado |
|---|---|---|---|
| 78 LS 201, 001F | 9, traje 32 | 251 | De espaldas en (172,101). |
| 78 LS 201, 0031 | 2, traje 11 | 250 | De frente en (147,101). |
| 78 LS 201, 0041 | Protagonista | 247 | Se vuelve hacia el altar en (145,142). |
| 78 LS 201, 0256 | 9 | 246 | Gira al frente al terminar la pregunta de 0231. |
| 45 LS 200, 0018 | 9 | 248 | Mira a la izquierda tras llegar a (178,132). |
| 45 LS 200, 0029 | Protagonista | 249 | Mira a la derecha tras llegar a (110,132). |

El área 1 de 78 usa la escala interpolada de 255 en y = 144 a 100 en y = 101. Los dos personajes del altar están en la línea superior y se dibujan a escala 100. Al acabar la pregunta de 0231, la orden de marcha de 0259 fija el destino del protagonista en (145,110). Las diez instrucciones de 0260 a 0269 ceden un ciclo cada una, sin esperar al actor. Con la escala de la sala la marcha se corta en (145,124). Se cotejaron los diez ciclos con la rutina B81C.

En 026A–027F el protagonista recibe las clases [150,148], pasa a la sala 45, aparece en (140,160) y la cámara lo sigue. La coordenada inicial está por debajo del borde inferior de la zona transitable de [0045.json](../game/rooms/0045.json), que termina en y = 141. Proyectarla sobre el suelo borraría la entrada desde fuera del encuadre.

[EX de 78](../src/salas/DISK_0003/LE/LF_0078/RO/EX.sc) detiene Var[78]. [EN de 45](../src/salas/DISK_0003/LE/LF_0045/RO/EN.sc) inicia Var[76] y sitúa al novio en (184,105) y a la novia en (140,105). El área central de este plano usa escala 255 y profundidad 0. No hay un cambio de traje al entrar.

[LS 200 de 45](../src/salas/DISK_0003/LE/LF_0045/RO/LS_0200.sc) deja un ciclo en 0007 y ordena las dos marchas seguidas, en 0008 y 000F. Espera al novio antes de orientarlo a la izquierda y después espera al protagonista. A este último le devuelve las clases [22,20], lo orienta a la derecha y lo fija en las coordenadas leídas en Var[140] y Var[141]. Solo entonces llega la réplica de 003E y, tras ella, las respuestas 124, 122, 123 y 121 en ese orden.

La orden 246 gira de espaldas al frente pasando por la izquierda. B81C devuelve izquierda, frente y frente en los tres ciclos. Con velocidad (8,2), los dos recorridos del altar tardan 14 ciclos cada uno.

## Comprobación

Ejecuta `python research/iglesia.py` para comprobar los disparadores, los giros y coordenadas, las diez esperas, las posiciones de ambas marchas y los primeros diálogos. El validador también coteja con el recurso original las imágenes del traje 105 y comprueba la máscara a la altura de los pies. Las pruebas de [isla.cpp](../tests/isla.cpp) y [salida_iglesia.py](../tests/salida_iglesia.py) cubren respectivamente el movimiento en el motor y el resultado en pantalla.
