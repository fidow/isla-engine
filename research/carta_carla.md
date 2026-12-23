# La carta y la incorporación de Carla

[Resultados reproducibles y límites de la comparación](fidelidad/duelos.md#retrato-y-carta-de-carla).

`python research/carta_carla.py` coteja los guiones en DISK01.LEC, el directorio de objetos y trajes de 000.LFL, el traje 68 en DISK05.LEC y las intervenciones de `game/dialogues/carla.json`. Las posiciones de instrucción son hexadecimales. Los identificadores y coordenadas se indican en decimal.

## Dos maneras de mostrar la carta

**Dar directamente.** SC 2 en 003F–0055 reconoce Dar, comprueba la clase 133 del destinatario y en 008C–009A exige una distancia máxima de 32 para ejecutar la entrada 80. OC 720 en 0059 pasa el objeto recibido a SC 136. Se detiene LS 200, Carla gira y el guion cede una vez. Si el objeto es distinto de 940, en 0201 responde «No quiero» y «eso.» en dos líneas, espera 30 unidades y reinicia LS 200. No entra en la sala 44.

Con 940, en 0018–0039 Guybrush y Carla pasan a la sala 44 en (134, 123) y (184, 123), mirándose. Tras la carga hay una cesión. El salto de 003C lleva a 01E1, limpia el mensaje y restaura el traje 1 y la pose 3. La salida común sigue en 0225. SC 136 no retira la carta del inventario ni escribe el bit de victoria 20. El bit 89 se activa en 027B, al terminar la espera exterior.

**Comunicar el secuestro.** SC 113 distingue en 0006 si se superó la prueba (bit 20). Con la victoria previa pasa por 0122 y encadena SC 61 en 0139. En SC 61 la opción 122 está condicionada por el bit 304 en 0195. Al elegirla se activa 89 en 0337, antes de leer la carta. Carla responde «¿Qué?  Eso es ridículo.». La pregunta «¿Qué es esto?» solo aparece si está en ejecución SC 136, según 03CC. En la conversación ordinaria se omite. La reacción directa dice «Oh no.» y la conversada «Oh, no.». También difieren «ésto» y «esto» en la aceptación. El verificador conserva las dos lecturas y los cortes de página.

## Traje 68 y tiempos

En LF 44, EN 0000–0011 bloquea y carga el traje 68 únicamente si se ejecuta SC 136 y está activo el modo de disco fijo. EX 0000 lo desbloquea. La mera disponibilidad del traje en el motor propio deja ambas rutinas sin asociación. La [visita del tendero](seguimiento.md) utiliza el mismo interior y no necesita esa carga.

El directorio 0C ubica el recurso en LF 19 del disco 5. Se comprobaron las diez celdas, sus posiciones y píxeles, la paleta, el indicador de espejo y las pistas de animación. Mirando a la derecha, las poses 6 y 7 corresponden a las acciones 25 y 29. Las dos pistas de cada acción terminan sin bucle. Las duraciones de las poses proceden del guion, con independencia del número de celdas.

| SC 136 | SC 61 | Tramo idéntico en ambos guiones |
|---|---|---|
| 0041–00B7 | 035E–03D4 | En disco fijo, si el traje es 1, cambiar a 68 y usar pose 6 durante veinte cesiones. Carla camina a (153, 118), espera la llegada y se vuelve hacia Guybrush. |
| 00CB | 03E8 | Pausa de 60 unidades antes de las dos frases de reacción. |
| 00F4–012B | 0412–0449 | Con el traje 68, una cesión previa, pose 7, cuatro cesiones más y restauración del traje 1. |
| 01E1–01F9 | 04FF–0517 | Al omitir la lectura, restablecer mensaje, traje y pose. |
| 0227–027A | 0539–058C | Marcha, vuelta al exterior, apertura y cierre de 722. |

Con el intervalo de seis unidades de SC 1 en 0760, el motor usa tres pasos a 30 Hz por cesión. Mostrar la carta ocupa 60 pasos. Guardarla ocupa tres de espera y doce con la pose 7. La pausa de reacción dura 33 pasos. Si se juega desde disquetes, SC 136 salta a 00A3, usa la pose 10 y aproxima a Carla hasta una distancia de 30. En 0128 recupera la pose 3. El código propio representa la variante de disco fijo.

## Regreso a la sala 61

Carla recibe la orden de caminar hacia (170, 90). Tras 30 unidades, incluso si sigue caminando, la orden 255 la detiene. El guion sitúa a Carla en (376, 73) y al protagonista en (370, 75), devuelve la cámara al protagonista y espera otras 30 unidades. Retira la interacción de 720 mediante la clase 152. Solo en la entrega directa llega a esperar a que Carla alcance la puerta 722 en (368, 67). El mapa del editor conecta estos puntos de Carla por la zona 7.

La puerta de (360, 48) se abre con el efecto 2. A las 30 unidades se retira a Carla, se cierra con el efecto 3 y se esperan 60 unidades. Estas órdenes son directas, independientes de SC 25 y SC 26.

El estado al llegar difiere entre ramas. EN 61 en 0055–0072 retira al actor 5 si 89 ya está activo. Con 89 apagado y SC 136 en ejecución omite LS 201 y conserva la colocación de la entrega. Al ejecutar EN 61 y la espera de SC 61 se ha comprobado que en la vía conversada Carla ya está ausente y la espera termina en el mismo ciclo. La entrega directa conserva a Carla durante once ciclos de marcha hacia la puerta. Su atajo adicional de Escape durante la salida permite terminarla sin esperar. La anulación original verificada cubre la lectura. El verificador estático no mide la cadencia del dibujo en DOS.
