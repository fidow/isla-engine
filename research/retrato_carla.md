# Los saludos de Carla en la sala 62

[Resultados reproducibles y límites de la comparación](fidelidad/duelos.md#retrato-y-carta-de-carla).

`python research/retrato_carla.py` coteja el directorio de objetos de 000.LFL, los guiones del disco 1, la sala del disco 4 y los seis textos españoles de esgrima.json y carla.json. Compara los bloques gráficos con los extraídos y los PNG del proyecto con los de la extracción. Los desplazamientos de guion son hexadecimales y se cuentan desde la primera instrucción.

## Dos entradas al retrato

* En SC 58 de LF 61, la prueba de Var 283 en 0005 deja pasar al retrato cuando el contador vale cero. En 000C se carga la sala 62 y en 000E se oculta el objeto 723. Después de la espera de 0012, el bit 21 distingue la primera presentación de una nueva visita. La primera activa el bit en 001B, muestra `dare` en 0020, espera el mensaje, dibuja 723 en 0060 y muestra `denied` en 0067. La otra muestra `return` en 0090, dibuja 723 en 00C5 después de esperar y muestra `again` en 00CC. Las ramas se reúnen en 00EC. La omisión pasa por 00F2 y deja activado el bit 21. En 0106 la cámara sigue al protagonista. Hay otra prueba del contador en 0109 y un incremento en 06A6.
* SC 61 carga la sala en 0025, oculta 723 en 0027 y espera en 002B. Muestra `already` en 002F, espera en 0050, cambia el estado de 723 a 1 en 0052 y muestra `what` en 0056. Tras esperar el mensaje en 0076 y el retardo en 0078, termina la secuencia en 007C, punto al que también va la omisión. Vuelve el seguimiento de cámara. Las órdenes 248 al actor 5 en 0080 y 0084 están separadas por una cesión. La [lectura de la carta](carta_carla.md) ocurre después.

Ambos saludos usan retardos de 30 unidades antes del primer texto y 10 después del segundo. El planificador deja pasar 6 y 2 ciclos respectivamente, 18 y 6 pasos del motor a 30 Hz. Las esperas del mensaje se suman a esos plazos. Cada frase indica actor 255, tinta 10 y posición (240,8). El motor toma ese punto como centro horizontal y borde superior del texto y ajusta las líneas al espacio disponible. La [prueba del retrato](retrato_melee.py) contrasta el dibujo y el contador de lectura de los seis textos con la fuente 2 a diez velocidades. En el nivel 6 la segunda frase de SC 58 se parte tras «he» y dura 69 pasos. La [sonda de voces](voces_melee.py) verifica también las intervenciones posteriores de SC 58, 61, 113, 121 y 136.

## Paleta e iluminación

El fondo mide 320 × 144. OC 723 sitúa la imagen de 88 × 80 en (184,40). Parte en estado cero. EN 62 comprueba Var 49 antes de cada cambio de color. En modo 4 aplica estas sustituciones al decorado.

| Índice destino | Color de origen | Píxeles del fondo | Píxeles del objeto |
|---|---|---|---|
| 8 | 4 | 260 | 24 |
| 6 | 5 | 337 | 264 |
| 2 | 3 | 15 | 0 |
| 10 | 15 | 0 | 0 |

Son recuentos por imagen, antes de superponerlas. En la residencia, F8 permite activar «Carla (modo 4)» en Equipo. La [tabla de índices](colores_modo4.md) se aplica al fondo y a 723 tanto con esta opción local como con el interruptor global. El texto usa la paleta habitual. EX 62 contiene solo la terminación.

SC 1 instala SC 5 en Var 28 en 0614. SC 5 ejecuta `lights(11,0,0)` y EN 62 repite la operación en 0034 incluso fuera del modo 4. En la referencia local del intérprete, el tercer argumento cero selecciona la escritura de la máscara de luces. La [prueba VGA](escalado.md#iluminación-vga) confirma que el valor 11 permite copiar el fondo. Variar los bits 1 y 8 no cambió la paleta del traje 36. Se han cotejado 124 imágenes completas del retrato, con y sin los cambios de EN 62. SC 5 está asociado al restablecimiento de luces y EN 62 a las cuatro sustituciones.
