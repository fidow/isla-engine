# Máquina de grog, banderines y accesos del astillero

En la sala 59, los listados de `src/salas/DISK_0004/LE/LF_0059/RO` distinguen la selección de verbo, la secuencia de la máquina y la animación del fondo. `python research/stan.py` contrasta sus operandos y las páginas de `game/dialogues/astillero.json` con la extracción.

## OC 671

La máquina ocupa un rectángulo de 32 × 40 desde (256, 48). El punto de aproximación es (268, 97). La numeración de verbos sigue SC 22 de la sala 10.

| Verbo | Entrada hexadecimal | Comportamiento |
|---|---|---|
| 90, predeterminado | 003C | Selecciona usar mediante Var[181] = 8. |
| 1, abrir | 0141 | machineOpen |
| 4, encender | 00FA | machineOn |
| 5, apagar | 0110 | machineOff, dos páginas |
| 6, empujar y 7, tirar | 00F6 | Ejecutan LS 200 sin cobrar. |
| 8, usar | 00B4 | Con el objeto 497 cobra un doblón y arranca LS 200. En otro caso espera a la cámara en 00CC y muestra machineCoins. |
| 9, mirar | 0042 | Seis páginas de machine con salto a 00AD y una página en blanco al final. |

En 00BB se llama al verbo interno 250 de OC 497 con [0,1]. El monedero de la sala 38 suma lo recibido y resta lo gastado. En `game/rooms/costa.hpp` se exige saldo positivo para pagar y se descuenta una sola unidad. El índice de respuestas directas solo reconoce abrir, encender y apagar porque las otras entradas incluyen control de flujo o instrucciones adicionales.

## LS 200

Tras esperar a la cámara en 0005, el guion imprime tres veces «Raca» con alineación izquierda. Las abscisas 421, 399 y 439 se miden restando el centro de la cámara. En una ventana de 320 píxeles equivalen a restar el borde izquierdo a las coordenadas siguientes.

| Instrucción | Posición en la sala | Color | Pasos de espera |
|---|---|---|---|
| 0012 | (261, 52) | 4 | 3 |
| 0030 | (239, 65) | 12 | 3 |
| 004E | (279, 70) | 4 | 7 |

Son efectos escritos de machineNoise. El guion no llama al mezclador. En 0065 y 0073 se muestran las páginas de machineEmpty. Entre ellas hay una espera y una orden de animación 246 en 006F. El motor reproduce los mensajes y las trece esperas de los ruidos. Quedan por contrastar la orden 246, la pausa en blanco al mirar y la sincronización de cámara de la respuesta sin monedas.

## LS 205

EN inicia LS 205 en 002E antes de comprobar la compra y la aparición de Stan. Cada pasada elige tres imágenes mediante sorteos en un intervalo inclusivo. En 008C se repite el sorteo si la imagen ya está activa. El contador avanza al dibujar, de modo que un grupo puede cambiar varias veces antes de la pausa de 00A3.

| Centro de cámara | Objetos elegibles |
|---|---|
| Menos de 192 | 693–701 |
| 192–239 | 696–701 |
| 240–343 | 699–701 |
| 344–428 | 699–704 |
| 429–455 | 699–707 |
| Desde 456 | 699–710 |

En `game/rooms/astillero.hpp` cada terna de imágenes comparte un estado. El centro es el desplazamiento horizontal más 160. Los sorteos usan los dos registros de ScriptRandom. Con los valores iniciales y centro 240, la primera pasada extrae 699, 701, 701 y 699. La segunda aparición de 701 se descarta, pero consume un sorteo. La prueba comprueba ambos registros tras dos pasadas. El estado del generador es local a los banderines. Falta comparar la secuencia con DOS en una partida que incluya sorteos de otros guiones. Los tres bloques conservan cobertura parcial.

## Accesos 680 y 681

Estos objetos sin nombre conectan dos niveles de la misma sala. La entrada 90 termina en 001B sin asignar verbo. La entrada genérica 255 lanza el guion local en 001C. En ambos guiones hay seis esperas de 0005 a 000A. Después se coloca al protagonista en el acceso opuesto (000B), se le ordena caminar (0012) y termina la secuencia (0019) sin esperar a que llegue.

| Objeto | Rectángulo inclusivo | Aproximación solicitada | Punto alcanzable | Guion | Reaparición | Destino |
|---|---|---|---|---|---|---|
| 680 | x 608–639, y 0–143 | (655,115) | (654,115) | LS 203 | (516,53) | (496,54) |
| 681 | x 472–639, y 0–63 | (516,53) | (512,52) | LS 204 | (655,115) | (600,115) |

El área 3 llega hasta x 654 entre y 114 y 119. El área 6 es un segmento de (386,56) a (512,52). El motor proyecta la aproximación sobre el mapa transitable. Para la salida usa las coordenadas literales, incluso al reaparecer fuera de la imagen de 640 píxeles. Proyectar también el destino superior lo desplazaría a (496,53). Los guiones dejan intactas las áreas y la tabla de rutas.

### Prioridad al pulsar

En DISK04.LEC, las imágenes OI de 675, 678, 680 y 681 empiezan respectivamente en 0x43B6C, 0x44927, 0x44937 y 0x4493F. Ese orden coincide con `0059.json`. En cambio, los bloques OC aparecen en el orden 678, 681, 680 y 675 (0x47B77, 0x47BEF, 0x47F45 y 0x48289). Los dos accesos tienen bloques OI vacíos de ocho bytes.

En el motor propio, el primer objeto interactivo de esos cuatro en el orden del JSON recibe el clic. En coordenadas de sala, (620,20) activa 680 aunque también cae en 681, (620,40) selecciona el barco 678 y (480,30) el 675. En (505,36) se activa 681. La prueba `tests/pueblo.cpp` recorre ambos sentidos y la intersección de los accesos. Falta comparar la prioridad real en DOS, que no se deduce únicamente de la colocación física de los bloques. Los cuatro guiones se consideran parciales.

## Cartel de la puerta

En LF 59, LS 202 alterna imágenes de 40 × 16 en (192,40) cada uno a tres intervalos de VAR_TIMER_NEXT. Usa las imágenes 684 a 686 con la puerta cerrada y 687 a 689 con la puerta abierta. El primer fotograma de cada serie coincide con la región del fondo o de la puerta 682, respectivamente. LS 201 abre la puerta y SC 56 puede cerrarla mediante SC 26.

No se encontró una llamada directa de inicio a LS 202 en los demás guiones locales. Las llamadas internas de 0034 y 0068 reinician la secuencia al cambiar la puerta. Queda comprobar en DOS si alguna ruta la inicia antes de activar la animación en el motor.
