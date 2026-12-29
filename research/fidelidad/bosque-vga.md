# LF 58. Las veinte salas del bosque

**Comparación directa.** El [controlador](../recorrido_vga_bosque.py) recorre las salas 201 a 220 con teclas y clics. Parte de `tesoro218.estado` de H-CMO-continua-f, con mapa y puente abierto. Para el rechazo al entrar sin mapa usa `mapa.estado` de inicio. En la copia local se leen la sala, el acceso, la zona de marcha, la posición y dirección, los objetos, las frases y el vídeo. El [ejecutable de contraste](../recorrido_vga_bosque.cpp) entra por el mismo objeto con los indicadores previos. Los clics pasan por `Coast`. No se fuerza la posición de llegada.

Las [medidas reproducibles](../recorrido_vga_bosque.json) contienen 291 comprobaciones, 47 salidas más dos caminos duplicados, tres regresos, 182 combinaciones de órdenes y objetos, 101 primeras filas de texto, tres bandas de aviso y dos imágenes del cartel al girar. Las imágenes de sala cubren 320 × 144 píxeles. La mochila ocupa otra zona. Cada canal se compara como un valor entre 0 y 63. Las firmas se calculan sobre palabras de 32 bits en orden de bytes de menor a mayor, con R en los bits 12 a 17, G en 6 a 11 y B en 0 a 5.

## Resultados por sala

**Coincide tras las correcciones.** Para cada sala se contrasta una vista de llegada y otra después de caminar. El personaje se aparta de los píxeles que tapaba al entrar. La composición estable reconstruida a partir de ambas imágenes coincide con el fondo y sus capas en todos los píxeles de las 20 salas. En 209 al llegar desde 217 y en 211 al llegar desde 204, un árbol deja solo un píxel distinto del fondo en la posición del jugador. La segunda vista deja visibles otras partes del personaje.

La columna de entrada indica sala previa y acceso. Las salidas se recorren en ambos sentidos cuando el destino es otra sala del bosque. En las capas se listan los objetos que forman la imagen, separados de los caminos interactivos. Los verbos se ensayan sobre todos los objetos con nombre de cada sala. Los caminos comunes 666 a 669 se ensayan con todos los verbos en 218 y 215 y con Ir a en cada conexión. Los cuadros se cuentan en la sala mostrada, incluidas las llegadas desde otra. La última columna mide los píxeles que cambiaron al corregir la composición de las luces para las mismas posiciones y fases.

| Sala | Origen → acceso | Salidas | Capas | Objetos probados | Posiciones | Cuadros | Píxeles corregidos |
| --- | --- | --- | --- | --- | --- | ---: | ---: |
| 201 | 206→669, 216→668 | 64,216,206 | 655,651,639,650,652,640 | Salidas | (294,110) y (89,98) | 40 | 48 |
| 202 | 203→669, 205→668 | 205,203 | 655,639,645,638,640,648,659 | 13 × 659 | (27,110) y (215,110) | 40 | 66 |
| 203 | 202→668, 215→666 | 215,202 | 641,653,655,642,654,638,664 | Salidas | (137,78) y (215,110) | 40 | 48 |
| 204 | 211→666, 212→669 | 211,212 | 649,653,655,648,654,650,665,660 | 13 × 660 | (137,78) y (202,110) | 40 | 55 |
| 205 | 202→666, 213→668, 217→669 | 202,213,217 | 641,639,653,642,640,654 | Salidas | (241,78) y (89,120) | 47 | 82 |
| 206 | 201→668 | 201 | 655,639,645,638,640,648,664 | Salidas | (294,110) y (102,110) | 33 | 27 |
| 207 | 211→666, 212→668, 219→669 | 211,212,219 | 647,643,639,644,650,640,665 | Salidas | (27,98) y (102,98) | 47 | 14 |
| 208 | 214→668, 219→669 | 214,219 | 649,639,643,650,640,648,659 | 13 × 659 | (294,110) y (89,98) | 40 | 51 |
| 209 | 217→669 | 61,217 | 639,655,649,640,648,650,662,502,661 | 13 × 662 | (27,110) y (215,98) | 87 | 16 |
| 210 | 214→669, 220→668 | 220,214 | 655,639,641,638,640,642,659 | 13 × 659 | (294,120) y (89,120) | 47 | 46 |
| 211 | 204→669, 207→666, 216→668 | 207,216,204 | 639,651,645,640,652,648,657 | 13 × 657 | (154,84) y (215,110) | 47 | 44 |
| 212 | 204→668, 207→666, 213→669 | 207,204,213 | 643,651,639,650,652,640 | Salidas | (294,110) y (89,98) | 47 | 43 |
| 213 | 205→666, 212→669, 220→668 | 205,220,212 | 641,653,655,642,654,638,663 | 13 × 663 | (139,78) y (215,120) | 47 | 34 |
| 214 | 208→666, 210→668 | 208,210 | 643,645,647,638,646,648 | Salidas | (294,110) y (202,110) | 40 | 5 |
| 215 | 203→666, 218→668, 220→669 | 203,218,220 | 655,639,647,638,640,648,659 | 659, 668, 669 | (294,110) y (89,110) | 54 | 74 |
| 216 | 201→669, 211→666 | 211,201 | 653,655,645,654,650,646,665 | Salidas | (29,78) y (102,110) | 40 | 8 |
| 217 | 205→669, 209→666 | 209,205 | 643,651,645,648,652,650,665 | Salidas | (27,110) y (202,110) | 40 | 17 |
| 218 | 85→668, 215→666 | 215,85 | 649,651,653,650,652,654,665 | 666, 667 | (294,110) y (102,110) | 33 | 49 |
| 219 | 207→666, 208→668 | 207,208 | 641,639,647,644,640,648,664,658 | 13 × 658 | (294,120) y (102,120) | 40 | 30 |
| 220 | 210→666, 213→668, 215→669 | 210,213,215 | 641,647,651,642,648,652,656 | 13 × 656 y alias 667 | (294,110) y (89,120) | 47 | 0 |

## Caminos y objetos

- **Corregido.** En los cuatro caminos, las órdenes dirigidas a una salida se resuelven como Ir a. Dar sin primer objeto y Hablar conservan la selección sin que el protagonista se desplace. El camino 667 remite al 666 en 218 y 220. El acceso de 207 desde 212 solo ofrece la vuelta por 668. Desde 211 y 219 se puede pasar a la otra de esas dos salas por 669 o 666.
- **Corregido.** El acceso 727 de 64 deja a Guybrush de frente en (121,89). En 61 el 719 lo deja en (13,124), mirando a la derecha. Desde ambas salas, al terminar el regreso automático por 866 en 85 se recupera el control en (72,86), de frente. Desde 218 se llega directamente por 866 a (71,86). Al volver a entrar por 668 se termina en (294,110), mirando a la izquierda.
- **Corregido.** Los diez objetos visibles con nombre y los cuatro tipos de camino se ensayan por separado con los doce verbos y el botón derecho. Se compara la respuesta completa de la primera página y la primera fila de 320 × 8 píxeles, incluida su posición. Las negativas genéricas se habían omitido. El botón derecho permite leer el campamento 656, la planta 657, los huesos 658, las flores 659, la raíz 660, el cartel 662 y la planta con raíz 663.
- **Corregido.** Coger las flores rojas de 202, 208 y 210 produce la negativa y no incorpora 670 al inventario. En 215 las flores son amarillas. Cogerlas incorpora 670 una sola vez. Sin mapa ni guía, 666 detiene al personaje en (255,80). Al usar 669, LS 200 lo hace regresar desde fuera de pantalla hasta (20,110). Las dos negativas son distintas y se pronuncian mirando al frente.
- **Corregido.** En 204 la primera inspección de la raíz conserva las pausas de OC 660, la pose 11 y las tres bandas de los discos 22, 36 y 114. La copia espera a una tecla o clic. En las tres se contrasta la banda completa de 320 × 12 y se comprueba que no desaparezca a los 270 cuadros. Se prueba una tecla, un clic derecho y uno izquierdo. Tras la devolución del control, volver a mirar produce la respuesta breve. [La prueba de pueblo](../../tests/pueblo.cpp) repite esa segunda visita tras guardar y cargar.
- **Corregido.** En 209 Encender, Empujar, Tirar y Usar mueven el cartel. Abrir, Cerrar, Apagar y Coger dan negativas. Se verifican ambos sentidos de giro, la interrupción del control y la imposibilidad de cruzar con el puente cerrado. La imagen intermedia de 661 se compara en [160,208) × [96,128). Durante el giro el bit 546 ya indica el destino lógico en la copia, mientras el objeto 502 sigue mostrando el estado anterior. En ese intervalo Isla conserva el estado mostrado y bloquea la entrada hasta terminar la acción.

## Luces y profundidad

**Corregido.** Los [actores 3 y 4](../../game/rooms/luciernagas.hpp) usan la máscara del primer plano y se ordenan con el protagonista y el tendero. El destello de (151,105) en 218 queda tapado por el árbol. En la segunda vista, el que pasa por (98,85) solo asoma un píxel junto al jugador. La [sonda de franjas](../recorrido_vga_franjas.py) registra los rectángulos que llegan a E4C6. Los cinco puntos de luz del traje 114 ocupan de X−3 a X+1 en el aviso de redibujado cuando mira a la izquierda y de X−1 a X+3 en los otros tres sentidos. En dos tomas adicionales del cruce por la derecha, el salto de X106 a X98 en 220 queda detrás del hombro y el de X218 a X211 en 209 se dibuja delante. La [regresión](../../tests/pueblo.cpp) cubre los dos puntos, otro destello con los cinco píxeles visibles y el primer cruce en 209. En el giro, la raíz y el regreso sin mapa se retoma SC 156 al salir de la secuencia.

**Coincide en las tomas.** Los datos incluyen 92 vistas con siete o trece cuadros cada una. Se exige una mayoría estricta para cada píxel al separar los insectos del plano estable. Se comparan después los 896 cuadros completos con los estados de luz observados, 41.287.680 píxeles. Al añadir los dos cruces se comprueban 898 cuadros y 41.379.840 píxeles. En 166 cuadros cambiaron 757 píxeles respecto a la composición anterior, 738 por la máscara y 19 por el orden de los actores. El [ensayo de azar](ampliacion-duelos.md#r57-y-r117-banderas-y-luciérnagas-con-el-azar-de-una-partida) comprueba por separado la generación y evolución de las luces durante 180 ciclos tras cada acceso. Aquí se usan las fases, coordenadas y orientaciones medidas en la copia para aislar el dibujo.

**Límites.** El recuento cubre las capas visibles en conjunto y el resultado del desplazamiento de Guybrush. No identifica qué imagen escribió un píxel idéntico al de otra capa. El motor deriva la orientación previa del tramo guardado. Las dos tomas de cruce no cubren un cambio de dirección simultáneo a un nuevo destino. Los cuadros de las transiciones a 61, 64 y 85 se evalúan por estado y retorno. Sus fondos son de otras salas. Se contrasta el primer texto visible de cada orden de LF 58, no la forma de cada letra de todas las páginas posteriores. Las pruebas de guardado y reanudación son del motor propio. Las instantáneas de la máquina original sirven para repetir un estado inicial.

## Reproducción

Compilar `research/recorrido_vga_bosque.cpp` como ejecutable de C++20 con las mismas cabeceras generadas para las pruebas. El primer comando solo usa las huellas ya medidas. El segundo requiere la [copia local y las instantáneas](../partida_vga.py).

```text
python -B -X utf8 research/recorrido_vga_bosque.py build/bosque.exe --repetir research/recorrido_vga_bosque.json
python -B -X utf8 research/recorrido_vga_bosque.py build/bosque.exe --inicio build/partidas/inicio --tesoro build/partidas/H-CMO-continua-f
```

En `inicio` figuran origen, sala, acceso, posesión del mapa, puente abierto, pétalo, raíz vista y bosque ya explorado. En `dato` se registran sala, X, Y, orientación, zona, pétalo, estado visible del puente, raíz vista, acceso, exploración y verbo. Las filas de `luces` contienen cuadro, X, Y y fase de cada actor y las dos X y orientaciones del ciclo anterior. El valor −1 indica que esa luz estaba oculta.

## Paso del tendero

El [análisis](../auditoria_comercio.md) y la [sonda de marcha](../auditoria_marcha_bosque.py) cubren 45 avances en seis salas. Coinciden los 40.429 píxeles de los 37 recortes visibles después de respetar la máscara de vegetación. Antes cambiaban 22 píxeles en 218, 537 en 203 y 632 en 202.

El [giro del cartel](../auditoria_cartel_bosque.py) cubre 85 pasos y nueve recortes con 105.984 píxeles. En el paso 67 la pose prematura alteraba 811 píxeles. Tras ajustar el inicio de la marcha coinciden los nueve recortes. Las regresiones están en [pueblo.cpp](../../tests/pueblo.cpp).
