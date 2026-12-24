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

Las tres impresiones de ruido usan la fuente 2 alineada a la izquierda. Los menús de Stan conservan la 1. [Sonda de glifos, colores y tiempos](fidelidad/comercio.md#fuentes-de-voz-y-de-menú).

Tras esperar a la cámara en 0005, el guion imprime tres veces «Raca» con alineación izquierda. Las abscisas 421, 399 y 439 se miden restando el centro de la cámara. En una ventana de 320 píxeles equivalen a restar el borde izquierdo a las coordenadas siguientes.

| Instrucción | Posición en la sala | Color | Pasos de espera |
|---|---|---|---|
| 0012 | (261, 52) | 4 | 9 |
| 0030 | (239, 65) | 12 | 9 |
| 004E | (279, 70) | 4 | 21 |

Son efectos escritos de machineNoise. El guion no llama al mezclador. En 0065 y 0073 se muestran las páginas de machineEmpty. Entre ellas hay una espera y una orden de animación 246 en 006F. El motor reproduce los mensajes y las trece cesiones, que ocupan 39 pasos. La prueba de [la máquina y el inventario](fidelidad/comercio.md) mide los ruidos, el giro 246 y la espera de la cámara sin monedas con el intérprete. La espera en 00CC compara columnas de ocho píxeles. Con centro objetivo 268 se reanuda al entrar en 264–271.

Al terminar Mirar, [maquina_espacio.py](maquina_espacio.py) comprueba que OC 671 en 00AE borra el texto anterior sin dejar píxeles ni máscara. El contador de mensaje de 63 unidades dura 11 ciclos, pero la orden termina en ese mismo despacho. SC 18 bloquea la entrada al abrir la escena y SC 19 la devuelve antes de 00AE. El gestor acepta el siguiente clic en ese mismo ciclo. [Medición VGA con las cuatro fuentes](fidelidad/comercio.md#ranuras-de-la-casa-y-espacio-final-de-la-máquina).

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

En `game/rooms/astillero.hpp` cada terna de imágenes comparte un estado. El centro es el desplazamiento horizontal más 160. Los sorteos usan los dos registros de ScriptRandom. Con los valores iniciales y centro 240, la primera pasada extrae 699, 701, 701 y 699. La segunda aparición de 701 se descarta, pero consume un sorteo. [check_flags](comercio.py) coteja 60 pasadas de LS 205 con las 180 muestras del motor, incluidas las imágenes y ambos registros. Estos registros se conservan separados de los sorteos de otros guiones, que no se intercalan en el ensayo.

## Accesos 680 y 681

Estos objetos sin nombre conectan dos niveles de la misma sala. La entrada 90 termina en 001B sin asignar verbo. La entrada genérica 255 lanza el guion local en 001C. En ambos guiones hay seis esperas de 0005 a 000A. Después se coloca al protagonista en el acceso opuesto (000B), se le ordena caminar (0012) y termina la secuencia (0019) sin esperar a que llegue.

| Objeto | Rectángulo inclusivo | Aproximación solicitada | Punto alcanzable | Guion | Reaparición | Destino |
|---|---|---|---|---|---|---|
| 680 | x 608–639, y 0–143 | (655,115) | (654,115) | LS 203 | (516,53) | (496,54) |
| 681 | x 472–639, y 0–63 | (516,53) | (512,52) | LS 204 | (655,115) | (600,115) |

El área 3 llega hasta x 654 entre y 114 y 119. El área 6 es un segmento de (386,56) a (512,52). El motor proyecta la aproximación sobre el mapa transitable. Para la salida usa las coordenadas literales, incluso al reaparecer fuera de la imagen de 640 píxeles. Proyectar también el destino superior lo desplazaría a (496,53). Los guiones dejan intactas las áreas y la tabla de rutas.

### Prioridad al pulsar

En DISK04.LEC, las imágenes OI de 675, 678, 680 y 681 empiezan respectivamente en 0x43B6C, 0x44927, 0x44937 y 0x4493F. Ese orden coincide con `0059.json`. En cambio, los bloques OC aparecen en el orden 678, 681, 680 y 675 (0x47B77, 0x47BEF, 0x47F45 y 0x48289). Los dos accesos tienen bloques OI vacíos de ocho bytes.

La [sonda de selección](seleccion_dos.py) ejecuta la carga de la sala y la búsqueda originales. El objeto 681 recibe los clics en (620,20), (480,30) y (505,36), el barco 678 en (620,40) y el acceso 680 en (630,111). Cambian 28 celdas que antes se resolvían por el orden de las imágenes. La brújula 800 también admite el clic en (232,16) hasta su recogida. [check_selection](comercio.py) coteja 1.440 celdas de 8 × 8 en cada estado. La prueba nativa recorre ambos accesos y sus 18 pasos de espera.

## Cartel de la puerta

En LF 59, LS 202 alterna imágenes de 40 × 16 en (192,40) cada uno a tres intervalos de VAR_TIMER_NEXT. Usa las imágenes 684 a 686 con la puerta cerrada y 687 a 689 con la puerta abierta. El primer fotograma de cada serie coincide con la región del fondo o de la puerta 682, respectivamente. LS 201 abre la puerta y SC 56 puede cerrarla mediante SC 26.

La [búsqueda de llamadas directas e indirectas](astillero_luces.md) encontró únicamente dos reinicios en la sala 59, en 0034 y 0068. No se ha identificado una primera invocación. La animación queda disponible en F8 para ensayarla de forma aislada.
