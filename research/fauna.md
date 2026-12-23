# Superficie y fauna submarina de la sala 42

Los guiones están en `src/salas/DISK_0002/LE/LF_0042/RO`. Los desplazamientos están en hexadecimal. Los identificadores de actor, objeto, traje y pose son decimales. La identificación visual de los trajes procede de las hojas de imágenes y sus tablas de animación.

## Activación al entrar

EN distingue dos niveles de detalle. En 007C–0086, si la velocidad de máquina supera cero, activa LS 202 y LS 207 con el actor 5. En 008C–00B7, si la velocidad vale 2, añade el actor 8 y dos instancias de LS 206 con los actores 3 y 4. En 00BD–00C6 inicia los guiones de la cuerda, el límite de aire y el encuentro posterior sobre el muelle y bloquea la zona 0.

| Actor | Traje | Representación | Activación |
| --- | --- | --- | --- |
| 3 y 4 | [61](../assets/sprites/0061.png) | Dos peces individuales con giros y rutas propias | LS 206 |
| 5 | [62](../assets/sprites/0062.png) | Un banco compuesto por varias capas de peces pequeños | LS 207 |
| 8 | [64](../assets/sprites/0064.png) | Algas que ondulan en una posición fija | EN |

LS 202 dibuja los objetos 587 a 591 consecutivamente y vuelve al primero. Cada dibujo va seguido de una pausa de un fotograma. Los cinco objetos de [la sala](../game/rooms/0042.json) comparten un rectángulo de 320 × 8 píxeles en (0,40). Es la superficie del agua.

## Peces individuales

LS 206 inicializa el [traje 61](../assets/animations/0061.json) a escala 255 con la pose 1 en reposo. En 0015–003A la X inicial es la suma de dos sorteos de 0 a 200 y la Y inicial está entre 90 y 110. El guion permite empezar fuera de los 320 píxeles visibles.

En 0041–0071 sortea tres valores de 0 a 167, los suma y resta 90. El destino horizontal va de −90 a 411. El cociente entero de la diferencia horizontal entre 30 debe ser distinto de cero, de modo que se repite el sorteo si la distancia es menor que 30. En 0074–0098 ajusta la altura en un valor de −10 a 10 y limita el resultado a 70–120.

La velocidad horizontal se elige entre 4 y 10. En 00AA–00B4 hay dos pausas si el sorteo de 0 a 2 da un valor distinto de cero. En 00B5–00CC el giro se produce al cambiar de dirección o por elección aleatoria. La pose 3 dura tres pausas, la orden 249 orienta a la derecha y la 248 a la izquierda. La pose 4 dura otras tres pausas antes de continuar en la pose 2. Para ambas orientaciones horizontales, las poses 3 y 4 usan las secuencias sin bucle `6, 7, 4` y `4, 7, 6`. La pose 2 repite `0, 1, 2, 1`.

En 00FC–012A se inicia el movimiento con cuatro unidades extra de velocidad horizontal. Tras una pausa se repite la orden con la velocidad normal. La velocidad vertical se mantiene en 2. Al llegar se elige un destino nuevo.

## Banco de peces y algas

LS 207 elige una velocidad horizontal de 4 a 8 en 0000 antes de entrar en el ciclo de cruces. En cada pasada sortea una altura de 65 a 85 y un sentido de desplazamiento entre X igual a −50 y X igual a 370. En 0074–008A decide por separado si añade cada pose de 3 a 7 a la marcha. Después de cruzar espera 60, 120, 180 o 240 unidades y vuelve a 0024. Conserva la magnitud de la velocidad.

En el [traje 62](../assets/animations/0062.json), la pose 2 anima el primer pez en la capa 0. Las poses 3 a 6 añaden las capas 1 a 4. Para la pose 7, la acción 29 orientada a la derecha incorpora la capa 5. La acción 28 orientada a la izquierda solo contiene marcas de reanudación en las capas anteriores. Por eso se ven hasta seis peces hacia la derecha y hasta cinco hacia la izquierda.

El actor 8 se coloca en (220,120) con la orden 250. En el [traje 64](../assets/animations/0064.json) solo la acción 6, pose 1 de frente, contiene imágenes. Repite los fotogramas `0, 1, 2, 1, 2, 3, 4, 3, 2, 3, 2, 1`.

## Alcance del motor

[Fall](../game/cinematics/muelle.hpp) inicia [Fauna](../game/cinematics/fauna.hpp) al pasar a la fase submarina. El motor reproduce la variante de velocidad 2 y usa un generador independiente. La espera del banco dura 33, 63, 93 o 123 pasos a 30 Hz. Las capas opcionales se combinan mediante [Actor::renderActions](../engine/animation/actor.hpp).

Se midieron las dos fases de los giros y 72 combinaciones de profundidad. No hay un registro completo de los sorteos que conducen a una trayectoria libre durante toda la escena. LS 208–210 corresponden a [los dos paseantes sobre el agua](muelle.md#paseantes-en-la-sala-42). Su visita es independiente del ciclo de peces. El control `python research/muelle.py --check --comparar` verifica las instrucciones de entrada, la geometría de la superficie y las secuencias y capas de los trajes.

[Mediciones y pruebas de regresión de esta escena](fidelidad/pueblo.md#fauna-y-paseantes).
