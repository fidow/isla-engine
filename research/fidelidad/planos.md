# R171 · Composición, trajes y planos de profundidad

[Resumen de planos y oclusión de personajes](cierre-taberna.md#r171) · [rejas de la cárcel](cierre-pueblo.md#r153).

## Qué se compara

* [Índices y recursos](../planos-vga.md). La decodificación independiente comprueba 83 paletas, 81 fondos, 606 imágenes de objeto y 6.083.904 índices. Las salas 88 y 94 tienen altura cero. Otros 333 registros de objeto solo contienen cabecera.
* **Comparación directa de máscaras.** [La sonda de los planos](../planos_dos.py) ejecuta las rutinas de la copia de referencia con cada imagen todavía dentro de su sala. Coinciden los 63 planos de fondo y los 598 de objeto, 6.283 columnas y 5.051.840 bits. Incluye los **80 bits** cuya lectura no se podía resolver al limitarse al bloque individual. Los últimos dos bytes de cada plano se rellenan con AA, A0, 91, 08 y C8 en hexadecimal para 356, 357, 358, 377 y 842 respectivamente. La [comprobación estricta](../planos_vga.py) sigue marcando esos límites del formato. No son cinco discrepancias de imagen.
* **Comparación directa de celdas y orden.** El origen y desplazamiento de 3.052 celdas en 120 trajes coincide con DDFC. De ellas 184 desplazan la capa siguiente. [El ensayo de orden](../orden_actores.py) reproduce B83E en 6.491 escenas preparadas con 40.509 posiciones, incluidas igualdades de altura y ranuras sin traje. Las [pruebas de escala y recorte](../escalado.md) incluyen la polea y los dos planos del fondo.
* **Discrepancias corregidas y cubiertas.** De las 23 imágenes sin vínculo inicial que pertenecen a la aventura, se recuperaron 91 y 904 en el [camarote](mar.md) y 759 en el [barco fantasma](../llave-fantasma.md). El [inventario de las 23](sueltos.md) incluye las condiciones y límites de las otras 20. Quedan fuera las 18 de la sala 90 retirada. La [prueba del generador](../../tests/mascaras_objetos.py) verifica los datos y punteros de las 568 imágenes vinculadas y sus 574 planos en el paquete. Este recuento verifica el empaquetado. Las condiciones de aparición se comprueban por separado.

## Fondos y objetos superpuestos

**Comparado y coincidente en estados preparados.** [La sonda de pintado](../pintado_salas.py) ejecuta 48FC y 4A5A con los datos de sala de la copia local. Calcula por separado el orden de los objetos y las condiciones de sus padres. El [binario de prueba](../../tests/pintado.hpp) lee los bloques de imagen y de máscara desde el paquete compilado y usa las funciones de fondo y mosaico del motor. Conserva los índices para distinguir incluso dos tintas de RGB idéntico.

Las **2.883 vistas** comprenden 80 fondos sin objetos, las 568 imágenes vinculadas con sus ascendientes necesarios y las 2.235 parejas cuyas cajas se cruzan dentro de una sala. Coincidieron 134.622.720 índices visibles y 16.567.360 bytes de máscaras. En diez casos la condición de un padre impide ver juntos todos los objetos solicitados. Se verifica el resultado filtrado. Las vistas tienen 320 píxeles de ancho y la altura de su sala. La cámara empieza en el objeto o en el cruce, sin sobrepasar el extremo derecho de la sala.

Se preparan los estados y las coordenadas del archivo. Algunas parejas son incompatibles en partida normal. Esta prueba contrasta el compositor y el orden observado en las rutinas originales. Para contrastar qué decide activar el juego, la posición de los actores y los movimientos que cambian las coordenadas se usan los ensayos de cada escena.

## Recortes del motor frente a la referencia

[La comparación de escenas](../objetos_dos.py) obtiene del motor RGB sin comprimir. En la referencia se separan el dibujo VGA de cada actor, las máscaras de la sala y los índices de fondo y objeto de los discos. La sonda combina las capas en el orden indicado y compara el resultado con [prueba_escenas](../../tests/escenas.cpp). Son entradas preparadas y composiciones reconstruidas con rutinas originales. No se grabó la partida original completa.

| Sala y condición | Muestras | Píxeles RGB comparados | Resultado |
| --- | ---: | ---: | --- |
| 28 · Cruces por detrás, a igual Y y por delante de los actores 3 y 6 | 6 | 276.480 | Coinciden las capas de personajes con la máscara del fondo en la mitad derecha de la taberna. Se usan los trajes 1, 24 y 37. Los dos empates se fuerzan fuera de la zona transitable para comprobar la regla de orden. |
| 53 · Robo en el despacho | 32 | 185.472 | Coinciden el recorte de 996 durante la pelea y el de 885 con el protagonista delante. [Ensayos y límites](despacho.md). |
| 45 · Altar y aparición de 967 | 82 | 110.208 | Coinciden el recorte antes y después del cambio de pose y del vestido y las muestras de los pasos intermedios. Se comprobaron también 65 ciclos de marcha y giro en cuatro recorridos hasta la salida. |
| 41 · Carne, cacerola y pescado antes y después de cogerlos | 6 | 1.024 | Coinciden los seis recortes. La carne cambia 96 píxeles, la cacerola 102 y el pescado 53. |

En total son **126 muestras y 573.184 píxeles**. El ensayo del cruce deja transparente el resto del fondo para aislar a los personajes. El de la cocina usa el fondo y los objetos sin el jugador encima. La cacerola 333 ocupa 16 × 8 en (104,112). El fondo ya contiene la cacerola. Al cogerla se dibuja el hueco, igual que con la carne 331 y el pescado 378. Se comprueba también la restitución del estado inicial. El [ensayo de la gaviota](cocina.md) cubre el momento en que se puede coger el pescado.

## Reproducción

Los contrastes con las rutinas originales requieren la copia local, los listados y las dependencias de investigación. La compilación normal y las pruebas propias funcionan sin ellos.

```powershell
$bin = 'build/isla-windows-x64/Release'
python -B research/planos_vga.py --check
python -B research/planos_dos.py
python -B research/capas_traje.py
python -B research/escalado.py
python -B research/orden_actores.py "$bin/prueba_orden_actores.exe"
python -B research/objetos_dos.py "$bin/prueba_escenas.exe"
python -B research/objetos_sueltos.py
python -B research/pintado_salas.py "$bin/prueba_escenas.exe"
python -B research/camarote_vga.py "$bin/prueba_sopa.exe"
python -B tests/mascaras_objetos.py
```
